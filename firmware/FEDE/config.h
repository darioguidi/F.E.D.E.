#pragma once
// F.E.D.E. - configurazione (pin e parametri da regolare)

// ---- Display ILI9341 2.4" (SPI) ----
#define TFT_CS    15
#define TFT_DC     2
#define TFT_RST    4
// SCK=18, MOSI=23, MISO=19 (pin SPI standard dell'ESP32)

// ---- Touch XPT2046 (stesso bus SPI del display) ----
#define TOUCH_CS   5

// ---- MPU6050 (I2C) ----
#define I2C_SDA   21
#define I2C_SCL   22
#define MPU_ADDR  0x68

// ---- Radar HLK-LD2450 (seriale 256000 baud, livelli 3,3 V) ----
// TX del radar -> GPIO 34 (RX dell'ESP32). L'RX del radar non serve.
#define RADAR_RX      34
#define RADAR_TX      17          // uscita seriale dell'ESP32 verso il radar: non collegata
#define RADAR_BAUD    256000
#define RADAR_MAX_MM  2000        // persona piu' lontana di cosi' = non presente
#define RADAR_PERSO_MS 1500       // senza bersagli per questo tempo = nessuno
#define RADAR_SEGUI   true        // gli occhi seguono la persona
#define RADAR_VERSO_X 1           // se gli occhi guardano dalla parte sbagliata metti -1
#define RADAR_DEBUG   false       // true = stampa i bersagli sul monitor seriale (115200)

// ---- Servo FS90R (rotazione continua) ----
#define SERVO_SX  25
#define SERVO_DX  26
#define STOP_US_SX 1500   // impulso "fermo": regola se la ruota striscia
#define STOP_US_DX 1500
#define VERSO_SX    1     // se la ruota gira al contrario metti -1
#define VERSO_DX   -1
#define ESCURSIONE_US 200 // velocita' massima usata (piu' basso = piu' lento)
#define VEL_AVANTI 60     // % di ESCURSIONE_US
#define VEL_GIRO   50

// ---- Comportamento ----
#define USA_RADAR             true
#define DORMI_DOPO_MS         60000UL   // senza nessuno vicino per 1 min -> dorme
#define FRASE_MIN_MS          180000UL  // frase spontanea ogni 3..7 min
#define FRASE_MAX_MS          420000UL
#define SOGLIA_SCOSSA_G       0.6f      // scostamento da 1g che conta come "colpo"
#define PICCHI_SCOSSA         3         // colpi ravvicinati per dire "scosso"
#define ANGOLO_SOLLEVATO_GRADI 35       // inclinazione oltre la quale si ferma
#define PRESSIONE_LUNGA_MS    1500      // tocco lungo = cambia modalita'
#define DURATA_BLINK          160
