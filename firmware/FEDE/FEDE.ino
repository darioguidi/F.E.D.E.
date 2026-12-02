// F.E.D.E. - firmware ESP32
// Occhi animati, modalita' FERMO/GIRO, reazione allo scossone, sonno/risveglio col radar LD2450
// (gli occhi seguono la persona), carezza sul touch, frasi casuali sullo schermo.
#include <SPI.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_ILI9341.h>
#include <XPT2046_Touchscreen.h>
#include <ESP32Servo.h>
#include "config.h"
#include "frasi.h"

Adafruit_ILI9341 tft(TFT_CS, TFT_DC, TFT_RST);
XPT2046_Touchscreen touch(TOUCH_CS);
Servo servoSx, servoDx;

// ---------- Stato ----------
enum Espressione { NORMALE, FELICE, AMORE, ARRABBIATO, STORDITO, DORME };
enum Azione { PAUSA, AVANTI, INDIETRO, GIRA_SX, GIRA_DX };

const int CW = 140, CH = 130;            // area di disegno di un occhio
const int OCCHIO_X[2] = {90, 230};       // centri sullo schermo 320x240
const int OCCHIO_Y = 105;
const int TESTO_Y = 185;                 // fascia testo sotto gli occhi
GFXcanvas16 canvas(CW, CH);
uint16_t COL_OCCHI, COL_CUORE;

Espressione espressioneTemp = NORMALE;
unsigned long espressioneFino = 0;
bool dormendo = false;
bool modoGiro = false;
bool inclinato = false;
bool motoriAttivi = false;
Azione azione = PAUSA;
unsigned long azioneFine = 0, bloccoMotoriFino = 0;
float sguardoX = 0, sguardoTarget = 0;
unsigned long prossimoSguardo = 0, prossimoBlink = 0, inizioBlink = 0;
bool blinking = false;
unsigned long testoFino = 0, prossimaFrase = 0, ultimaPresenza = 0;
bool mpuOk = false;
float riposo[3] = {0, 0, 1};             // direzione della gravita' a robot fermo

// ---------- Testo ----------
void mostraTesto(const char *testo, unsigned long durata) {   // durata 0 = resta
  tft.fillRect(0, TESTO_Y, 320, 240 - TESTO_Y, ILI9341_BLACK);
  tft.setTextColor(ILI9341_WHITE);
  tft.setTextSize(2);
  String s(testo);
  for (int riga = 0; riga < 2 && s.length() > 0; riga++) {
    int taglio = s.length();
    if (taglio > 26) { taglio = s.lastIndexOf(' ', 26); if (taglio <= 0) taglio = 26; }
    String parte = s.substring(0, taglio);
    s = s.substring(taglio);
    s.trim();
    tft.setCursor((320 - parte.length() * 12) / 2, TESTO_Y + 6 + riga * 22);
    tft.print(parte);
  }
  testoFino = durata ? millis() + durata : 0;
}

// ---------- Occhi ----------
void mostraEspressione(Espressione e, unsigned long durata) {
  espressioneTemp = e;
  espressioneFino = millis() + durata;
}

Espressione espressioneAttuale(unsigned long now) {
  if (now < espressioneFino) return espressioneTemp;
  return dormendo ? DORME : NORMALE;
}

void disegnaOcchio(bool sinistro, Espressione e, float apertura, int dx) {
  canvas.fillScreen(ILI9341_BLACK);
  int cx = CW / 2 + dx, cy = CH / 2;
  switch (e) {
    case NORMALE: {
      int h = max(6, (int)(90 * apertura));
      canvas.fillRoundRect(cx - 40, cy - h / 2, 80, h, min(20, h / 2), COL_OCCHI);
      break;
    }
    case FELICE:                          // arco tipo ^ ^
      canvas.fillRoundRect(cx - 40, cy - 45, 80, 90, 20, COL_OCCHI);
      canvas.fillCircle(cx, cy + 40, 48, ILI9341_BLACK);
      break;
    case AMORE:                           // cuoricini
      canvas.fillCircle(cx - 19, cy - 12, 22, COL_CUORE);
      canvas.fillCircle(cx + 19, cy - 12, 22, COL_CUORE);
      canvas.fillTriangle(cx - 40, cy - 2, cx + 40, cy - 2, cx, cy + 45, COL_CUORE);
      break;
    case ARRABBIATO: {                    // sopracciglio inclinato verso il centro
      canvas.fillRoundRect(cx - 40, cy - 40, 80, 80, 20, COL_OCCHI);
      int top = cy - 41;
      if (sinistro) canvas.fillTriangle(cx - 45, top, cx + 45, top, cx + 45, top + 40, ILI9341_BLACK);
      else          canvas.fillTriangle(cx - 45, top, cx + 45, top, cx - 45, top + 40, ILI9341_BLACK);
      break;
    }
    case STORDITO:                        // X X
      for (int o = -4; o <= 4; o++) {
        canvas.drawLine(cx - 30 + o, cy - 30, cx + 30 + o, cy + 30, COL_OCCHI);
        canvas.drawLine(cx + 30 + o, cy - 30, cx - 30 + o, cy + 30, COL_OCCHI);
      }
      break;
    case DORME:                           // occhi chiusi
      canvas.fillRoundRect(cx - 40, cy + 20, 80, 8, 4, COL_OCCHI);
      break;
  }
  tft.drawRGBBitmap(OCCHIO_X[sinistro ? 0 : 1] - CW / 2, OCCHIO_Y - CH / 2, canvas.getBuffer(), CW, CH);
}

void aggiornaOcchi(unsigned long now) {
  static unsigned long ultimoFrame = 0;
  static int ultimaE = -1, ultimaX = 999, ultimaA = -1;
  if (now - ultimoFrame < 33) return;     // ~30 fps
  ultimoFrame = now;

  float apertura = 1.0f;
  if (!blinking && now >= prossimoBlink) { blinking = true; inizioBlink = now; }
  if (blinking) {
    unsigned long t = now - inizioBlink;
    if (t >= DURATA_BLINK) { blinking = false; prossimoBlink = now + random(2500, 6000); }
    else apertura = fabs((float)t - DURATA_BLINK / 2.0f) / (DURATA_BLINK / 2.0f);
  }

  if (now >= prossimoSguardo) {
    const int pos[] = {-20, 0, 0, 20};
    sguardoTarget = dormendo ? 0 : pos[random(4)];
    prossimoSguardo = now + random(1500, 4000);
  }
  sguardoX += (sguardoTarget - sguardoX) * 0.25f;

  Espressione e = espressioneAttuale(now);
  int x = (int)sguardoX, a = (int)(apertura * 20);
  if (e == ultimaE && x == ultimaX && a == ultimaA) return;   // niente da ridisegnare
  ultimaE = e; ultimaX = x; ultimaA = a;
  disegnaOcchio(true, e, apertura, x);
  disegnaOcchio(false, e, apertura, x);
}

// ---------- Motori ----------
void motori(int sx, int dx) {             // velocita' -100..100
  if (!motoriAttivi) {
    servoSx.attach(SERVO_SX, 500, 2500);
    servoDx.attach(SERVO_DX, 500, 2500);
    motoriAttivi = true;
  }
  servoSx.writeMicroseconds(STOP_US_SX + VERSO_SX * sx * ESCURSIONE_US / 100);
  servoDx.writeMicroseconds(STOP_US_DX + VERSO_DX * dx * ESCURSIONE_US / 100);
}

void motoriStop() {                       // staccando il segnale le ruote non strisciano
  if (!motoriAttivi) return;
  servoSx.writeMicroseconds(STOP_US_SX);
  servoDx.writeMicroseconds(STOP_US_DX);
  servoSx.detach();
  servoDx.detach();
  motoriAttivi = false;
}

void aggiornaGiro(unsigned long now) {
  if (!modoGiro || dormendo || inclinato || now < bloccoMotoriFino) { motoriStop(); return; }
  if (now >= azioneFine) {
    if (azione != PAUSA) {
      azione = PAUSA;
      azioneFine = now + random(2000, 5000);
    } else {
      int r = random(10);
      if (r < 4)      { azione = AVANTI;   azioneFine = now + random(600, 1500); }
      else if (r < 6) { azione = INDIETRO; azioneFine = now + random(400, 900); }
      else if (r < 8) { azione = GIRA_SX;  azioneFine = now + random(300, 800); }
      else            { azione = GIRA_DX;  azioneFine = now + random(300, 800); }
    }
  }
  switch (azione) {
    case PAUSA:    motoriStop(); break;
    case AVANTI:   motori(VEL_AVANTI, VEL_AVANTI); break;
    case INDIETRO: motori(-VEL_AVANTI, -VEL_AVANTI); break;
    case GIRA_SX:  motori(-VEL_GIRO, VEL_GIRO); sguardoTarget = -20; prossimoSguardo = azioneFine; break;
    case GIRA_DX:  motori(VEL_GIRO, -VEL_GIRO); sguardoTarget = 20;  prossimoSguardo = azioneFine; break;
  }
}

// ---------- Eventi ----------
void svegliati(unsigned long now) {
  dormendo = false;
  ultimaPresenza = now;
  mostraEspressione(FELICE, 2000);
  mostraTesto(FRASE(FRASI_SALUTO), 3000);
  prossimaFrase = now + random(FRASE_MIN_MS, FRASE_MAX_MS);
}

void addormentati() {
  dormendo = true;
  motoriStop();
  mostraTesto("Zzz...", 0);
}

void reagisciScossa(unsigned long now) {
  if (dormendo) dormendo = false;
  ultimaPresenza = now;
  motoriStop();
  bloccoMotoriFino = now + 3000;
  mostraEspressione(STORDITO, 2500);
  mostraTesto(FRASE(FRASI_SCOSSO), 3000);
}

void carezza(unsigned long now) {
  if (dormendo) svegliati(now);
  ultimaPresenza = now;
  motoriStop();
  bloccoMotoriFino = now + 2500;
  mostraEspressione(AMORE, 2500);
  mostraTesto(FRASE(FRASI_DOLCI), 4000);
}

void cambiaModo(unsigned long now) {
  modoGiro = !modoGiro;
  motoriStop();
  azione = PAUSA;
  azioneFine = now + 1500;
  mostraEspressione(FELICE, 1500);
  mostraTesto(modoGiro ? "Modalita' GIRO" : "Modalita' FERMO", 2000);
}

// ---------- Touch: tocco breve = carezza, tocco lungo = cambia modalita' ----------
void aggiornaTouch(unsigned long now) {
  static unsigned long ultimaLettura = 0, inizio = 0, ultimoVisto = 0;
  static bool premuto = false, lungoFatto = false;
  if (now - ultimaLettura < 20) return;
  ultimaLettura = now;

  if (touch.touched()) ultimoVisto = now;
  bool attivo = premuto ? (now - ultimoVisto < 80) : (ultimoVisto == now);   // filtra i "buchi" del touch
  if (attivo && !premuto) { premuto = true; inizio = now; lungoFatto = false; }
  else if (attivo && !lungoFatto && now - inizio > PRESSIONE_LUNGA_MS) { lungoFatto = true; cambiaModo(now); }
  else if (!attivo && premuto) { premuto = false; if (!lungoFatto) carezza(now); }
}

// ---------- MPU6050 ----------
bool mpuLeggi(float a[3]) {
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(0x3B);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((uint16_t)MPU_ADDR, (uint8_t)6) != 6) return false;
  for (int i = 0; i < 3; i++) {
    int16_t v = (Wire.read() << 8) | Wire.read();
    a[i] = v / 16384.0f;                  // scala +-2g
  }
  return true;
}

void mpuInit() {
  Wire.begin(I2C_SDA, I2C_SCL);
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(0x6B);                       // esci dallo sleep
  Wire.write(0);
  mpuOk = Wire.endTransmission() == 0;
  if (!mpuOk) { Serial.println("MPU6050 non trovato"); return; }
  delay(100);
  // calibrazione: il robot deve stare fermo e in piano all'accensione
  float s[3] = {0, 0, 0}, a[3];
  int n = 0;
  for (int i = 0; i < 50; i++) {
    if (mpuLeggi(a)) { for (int k = 0; k < 3; k++) s[k] += a[k]; n++; }
    delay(10);
  }
  float m = sqrt(s[0] * s[0] + s[1] * s[1] + s[2] * s[2]);
  if (n > 0 && m > 0) for (int k = 0; k < 3; k++) riposo[k] = s[k] / m;
}

void aggiornaSensori(unsigned long now) {
  static unsigned long ultimaLettura = 0, ultimoPicco = 0, inclinatoDa = 0;
  static int picchi = 0;
  if (!mpuOk || now - ultimaLettura < 20) return;
  ultimaLettura = now;
  float a[3];
  if (!mpuLeggi(a)) return;
  float mag = sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]);
  if (mag < 0.05f) return;

  // scossone: piu' colpi ravvicinati
  if (fabs(mag - 1.0f) > SOGLIA_SCOSSA_G && now - ultimoPicco > 80) { picchi++; ultimoPicco = now; }
  if (now - ultimoPicco > 600) picchi = 0;
  if (picchi >= PICCHI_SCOSSA) { picchi = 0; reagisciScossa(now); }

  // sollevato o inclinato: angolo tra gravita' attuale e quella a riposo
  float cosAng = (a[0] * riposo[0] + a[1] * riposo[1] + a[2] * riposo[2]) / mag;
  if (cosAng < cos(ANGOLO_SOLLEVATO_GRADI * DEG_TO_RAD)) {
    if (!inclinatoDa) inclinatoDa = now;
    if (!inclinato && now - inclinatoDa > 700) {
      inclinato = true;
      motoriStop();
      mostraEspressione(ARRABBIATO, 2500);
      mostraTesto(FRASE(FRASI_SOLLEVATO), 2500);
    }
  } else {
    inclinatoDa = 0;
    inclinato = false;
  }
}

// ---------- Radar HLK-LD2450 ----------
// Trama di 30 byte: AA FF 03 00 | 3 bersagli x 8 byte | 55 CC.
// Bersaglio: x, y (mm), velocita' (cm/s), risoluzione; bit 15 = 1 -> positivo, 0 -> negativo.
HardwareSerial radar(2);
bool radarVisto = false;                 // c'e' qualcuno entro RADAR_MAX_MM
int radarX = 0, radarY = 0;              // posizione della persona piu' vicina (mm)
unsigned long radarUltimoBersaglio = 0, radarUltimaTrama = 0;

int16_t ld2450Valore(uint8_t lo, uint8_t hi) {
  uint16_t r = lo | (hi << 8);
  int16_t v = r & 0x7FFF;
  return (r & 0x8000) ? v : -v;
}

void radarDecodifica(const uint8_t *t, unsigned long now) {
  radarUltimaTrama = now;
  long migliore = -1;
  for (int i = 0; i < 3; i++) {
    const uint8_t *b = t + 4 + i * 8;
    bool vuoto = true;
    for (int k = 0; k < 8; k++) if (b[k]) { vuoto = false; break; }
    if (vuoto) continue;
    int x = ld2450Valore(b[0], b[1]), y = ld2450Valore(b[2], b[3]);
    long d2 = (long)x * x + (long)y * y;
    if (d2 > (long)RADAR_MAX_MM * RADAR_MAX_MM) continue;
    if (migliore < 0 || d2 < migliore) { migliore = d2; radarX = x; radarY = y; }
  }
  if (migliore >= 0) { radarVisto = true; radarUltimoBersaglio = now; }
  if (RADAR_DEBUG && migliore >= 0) {
    static unsigned long ultimaStampa = 0;
    if (now - ultimaStampa > 500) { ultimaStampa = now; Serial.printf("radar x=%d y=%d mm\n", radarX, radarY); }
  }
}

void radarLeggi(unsigned long now) {
  static const uint8_t INTESTAZIONE[4] = {0xAA, 0xFF, 0x03, 0x00};
  static uint8_t trama[30];
  static int n = 0;
  while (radar.available()) {
    uint8_t b = radar.read();
    if (n < 4) {                          // aggancio all'intestazione
      if (b == INTESTAZIONE[n]) trama[n++] = b;
      else if (b == INTESTAZIONE[0]) { trama[0] = b; n = 1; }
      else n = 0;
      continue;
    }
    trama[n++] = b;
    if (n == 30) {
      n = 0;
      if (trama[28] == 0x55 && trama[29] == 0xCC) radarDecodifica(trama, now);
    }
  }
  if (radarVisto && now - radarUltimoBersaglio > RADAR_PERSO_MS) radarVisto = false;
}

// ---------- Presenza e frasi ----------
void aggiornaPresenza(unsigned long now) {
  static bool avvisato = false;
  radarLeggi(now);
  if (!avvisato && now > 5000 && now - radarUltimaTrama > 5000) {
    avvisato = true;
    Serial.println("Radar LD2450: nessun dato (controlla TX del radar -> GPIO 34 e i 5V)");
  }
  if (radarVisto) ultimaPresenza = now;
  if (dormendo && radarVisto) svegliati(now);
  else if (!dormendo && now - ultimaPresenza > DORMI_DOPO_MS) addormentati();

  // occhi verso la persona: angolo orizzontale -> spostamento delle pupille
  if (RADAR_SEGUI && radarVisto && !dormendo && radarY > 0) {
    float ang = atan2((float)(RADAR_VERSO_X * radarX), (float)radarY) * RAD_TO_DEG;   // 0 = davanti
    sguardoTarget = constrain(ang / 45.0f * 25.0f, -25.0f, 25.0f);
    prossimoSguardo = now + 800;          // niente sguardi casuali mentre la segue
  }
}

void aggiornaFrasi(unsigned long now) {
  if (dormendo || now < prossimaFrase) return;
  mostraEspressione(FELICE, 2000);
  mostraTesto(FRASE(FRASI_DOLCI), 5000);
  prossimaFrase = now + random(FRASE_MIN_MS, FRASE_MAX_MS);
}

// ---------- Avvio e ciclo ----------
void setup() {
  Serial.begin(115200);
  randomSeed(esp_random());
  radar.begin(RADAR_BAUD, SERIAL_8N1, RADAR_RX, RADAR_TX);

  tft.begin(40000000);
  tft.setRotation(1);                     // orizzontale 320x240
  tft.fillScreen(ILI9341_BLACK);
  COL_OCCHI = tft.color565(0, 210, 255);
  COL_CUORE = tft.color565(255, 60, 120);
  touch.begin();

  ESP32PWM::allocateTimer(0);
  ESP32PWM::allocateTimer(1);
  servoSx.setPeriodHertz(50);
  servoDx.setPeriodHertz(50);

  mpuInit();

  unsigned long now = millis();
  prossimoBlink = now + 2000;
  svegliati(now);
}

void loop() {
  unsigned long now = millis();
  aggiornaTouch(now);
  aggiornaSensori(now);
  if (USA_RADAR) aggiornaPresenza(now);
  aggiornaFrasi(now);
  aggiornaGiro(now);
  aggiornaOcchi(now);
  if (testoFino && now > testoFino) {
    tft.fillRect(0, TESTO_Y, 320, 240 - TESTO_Y, ILI9341_BLACK);
    testoFino = 0;
  }
}
