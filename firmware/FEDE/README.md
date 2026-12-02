# F.E.D.E. - firmware

## Cosa fa
- **Occhi animati**: sbattono le palpebre e si guardano intorno.
- **Tocco breve** sullo schermo: è una carezza. Compaiono occhi a cuore e una frase dolce.
- **Tocco lungo** (1,5 s): passa dalla modalità **FERMO** alla modalità **GIRO** e viceversa. In GIRO fa brevi spostamenti casuali.
- **Scossone**: occhi a X e una frase buffa; i motori si fermano.
- **Sollevato o inclinato**: si arrabbia e ferma i motori.
- **Radar LD2450**: se non vede nessuno entro 2 m per 1 minuto si addormenta; si sveglia quando lei si avvicina. Da sveglio gli occhi la seguono.
- **Frasi spontanee**: ne mostra una ogni 3-7 minuti.

## Collegamenti
| Componente | Pin modulo | Collegato a |
|---|---|---|
| Display | VCC / GND / LED | 3V3 / GND / 3V3 |
| Display | CS / DC / RESET | GPIO 15 / 2 / 4 |
| Display | SCK / SDI(MOSI) / SDO(MISO) | GPIO 18 / 23 / 19 |
| Touch | T_CLK / T_DIN / T_DO | GPIO 18 / 23 / 19 (in comune col display) |
| Touch | T_CS / T_IRQ | GPIO 5 / non collegato |
| MPU6050 | VCC / GND / SDA / SCL | 3V3 / GND / GPIO 21 / GPIO 22 |
| LD2450 | 5V / GND / TX / RX | 5V dello shield / GND / GPIO 34 / non collegato |
| Servo SX | rosso / marrone / arancio | 5V dello shield / GND / GPIO 25 |
| Servo DX | rosso / marrone / arancio | 5V dello shield / GND / GPIO 26 |
| ESP32 | USB | uscita USB dello shield (cavo a gomito) |

- I servo vanno alimentati dai **5V dello shield**, mai dal 3V3 dell'ESP32.
- Il GND dell'ESP32 va collegato alla linea GND della breadboard, in comune con lo shield.

## Installazione (Arduino IDE 2)
1. **Board**: Preferenze → URL aggiuntive → `https://espressif.github.io/arduino-esp32/package_esp32_index.json`. Poi in Gestione schede installa **esp32 di Espressif**.
2. **Librerie** (Gestione librerie): `Adafruit ILI9341`, `Adafruit GFX Library`, `XPT2046_Touchscreen` (Paul Stoffregen), `ESP32Servo`.
3. Apri `FEDE/FEDE.ino`. Scheda: **ESP32 Dev Module**. Scegli la porta e premi Carica.
4. All'accensione il robot deve stare **fermo e in piano**: in quel momento calibra l'accelerometro.

## Taratura (in `config.h`)
- **Ruota che va al contrario**: inverti `VERSO_SX` o `VERSO_DX`.
- **Robot che non va dritto**: ritocca `STOP_US_SX` / `STOP_US_DX` di ±10, oppure usa la vite di taratura sul servo.
- **Robot troppo veloce**: abbassa `ESCURSIONE_US`.
- **Scossone che scatta da solo o non scatta**: cambia `SOGLIA_SCOSSA_G`.
- **Personalizzare le frasi**: modifica `frasi.h`.

## Limiti attuali
- **Niente audio**: nel carrello non c'è un altoparlante, quindi le frasi compaiono sullo schermo. Per la voce serve un modulo MAX98357A con un piccolo speaker.
- **Niente sensori anticaduta**: in modalità GIRO **può cadere dalla scrivania**. Per ora usala solo sul pavimento o su una superficie ampia. Per risolvere servono 2 sensori TCRT5000.
- **Niente LLM**: le frasi sono fisse. Si può aggiungere più avanti via Wi-Fi.

## Radar LD2450
- Comunica via seriale a 256000 baud: il **TX** del radar va al GPIO 34. Non ha un pin OUT.
- **Occhi che guardano dalla parte sbagliata**: in `config.h` metti `RADAR_VERSO_X` a `-1`.
- **Distanza utile**: `RADAR_MAX_MM` (2000 = 2 m). Oltre, la persona non conta.
- **Verifica**: metti `RADAR_DEBUG` a `true`, apri il monitor seriale a 115200 e muoviti davanti al radar: compaiono le coordinate. Se dopo 5 s compare "nessun dato", controlla il cavo TX e i 5V.
