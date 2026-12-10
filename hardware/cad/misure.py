# F.E.D.E. - quote dei componenti (mm), lette da fede_telaio.py.
# Il numero tra parentesi quadre rimanda alla riga di hardware/misure.md.
# Valori ATTUALI = da datasheet, annunci o modelli scaricati, NON ancora misurati sui pezzi reali.
# Quando hai le misure: cambia il valore qui, poi rigenera con  python hardware/cad/fede_telaio.py

# ===================== SERVO FS90R (FEETECH) - misurato 2026-12-10 con squadretta =====================
# Riferimento: il SOTTO delle alette (la faccia rivolta verso il fondo del servo).
SV_BODY_L = 23.2      # [1.1] corpo: lunghezza, senza alette
SV_BODY_W = 12.5      # [1.2] corpo: larghezza
SV_BODY_H = 16.7      # [1.3] corpo: dal fondo al sotto delle alette
SV_FL_L = 31.5        # [1.4] alette: lunghezza da punta a punta
SV_FL_T = 2.2         # [1.5] alette: spessore
SV_HOLE = (26.0, 29.0)  # [1.6] fori alette: interasse NON misurato (FS90R ~27,5): asola larga 26..29
SV_HOLE_D = 1.6       # [1.7] foro guida per vite M2 (diametro nel telaio)
SV_OFF = 5.2          # [1.8] albero: distanza dal centro del corpo (verso un'estremita')
SV_TOP_H = 10.8       # [1.9a] dal sotto delle alette alla cima della torretta (dove appoggia il mozzo)
SV_TIP = 13.3         # [1.9]  dal sotto delle alette alla punta dell'albero
SV_TUR_D = 11.8       # [1.11] torretta: diametro
SV_SPL_D = 4.6        # [1.11] albero scanalato: diametro

# ===================== RUOTA - misurata 2026-12-10 =====================
WHEEL_D = 60.0        # [2.1] diametro con gomma
WHEEL_W = 7.0         # [2.2] larghezza
WHEEL_HUB_D = 6.0     # [2.3] foro del mozzo: diametro
WHEEL_HUB_DEPTH = 4.0  # [2.3] foro del mozzo: profondita'

# ===================== RUOTINO CY-15A - misurato 2026-12-10 =====================
CS_L = 52.0           # [3.1] base: lunghezza (lungo la larghezza del robot)
CS_W = 36.5           # [3.1] base: larghezza
CS_BODY_H = 17.0      # [3.1] altezza del corpo che avvolge la sfera
CS_BALL_D = 15.88     # [3.5] sfera: diametro
CS_HOLE = 43.5        # [3.2] fori di fissaggio: interasse (fori 4,5 a 2 mm dalle estremita': 52 - 2*(2+2,25))
CS_H = 25.5           # [3.4] da terra (sfera) alla faccia di appoggio

# ===================== SHIELD 18650 =====================
# Coordinate locali: l = lungo il PCB (0 = bordo lato USB-A), w = sul lato corto (0 = bordo lato Type-C),
# h = in altezza (0 = faccia inferiore del PCB).
SH_L = 99.3           # [4.1] PCB: lunghezza
SH_PCB_W = 29.3       # [4.2] PCB: larghezza
SH_W = 30.9           # [4.2] larghezza massima, compresi componenti che sporgono dal bordo
SH_PCB_T = 1.6        # [4.3] PCB: spessore
SH_UNDER = 3.0        # [4.4] altezza massima sotto il PCB (cubetto sotto la scheda, da confermare). NON alzare: la batteria tocca la testa
SH_TOP = 22.0         # [4.5] altezza massima sopra il fondo del PCB (batteria compresa): misurati 25 dal tavolo - SH_UNDER
SH_TC = (70.3, 80.3)  # [4.6] presa Type-C: da/a lungo l (misurato 2026-12-10)
SH_TC_DEPTH = 7.3     # [4.7] presa Type-C: profondita' dal bordo w = 0 (sporge di 0,5 oltre il bordo)
SH_TC_H = 3.2         # [4.7] presa Type-C: altezza (sotto il PCB)
SH_BTN = (7.0, 15.0)  # [4.8] pulsante: da/a lungo l
SH_USBA_W = 12.5      # [4.9] presa USB-A: larghezza
SH_USBA_WC = 13.6     # [4.9] presa USB-A: centro lungo w
SH_USBA_H = 5.6       # [4.9] presa USB-A: altezza sopra il PCB
SH_USBA_OUT = 1.0     # [4.9] presa USB-A: sporgenza oltre il bordo l = 0 (misurato 2026-12-10)
SH_SW = (6.3, 16.3)   # [4.12] tasto di accensione: da/a lungo l. MISURATO: sta sul bordo w = 0, STESSO lato della Type-C, sopra il PCB
SH_SW_H = 3.5         # interruttore: altezza sopra il PCB
SH_BAT_WC = 14.65     # [4.13] batteria: centro lungo w
SH_BAT_LC = 53.2      # [4.13] batteria: centro lungo l
SH_HOLDER = (20.66, 77.0)  # portabatteria: larghezza x lunghezza
SH_HOLE_D = 4.0       # [4.10] 4 fori negli angoli: diametro (misurato ~4)
SH_HOLE_E = 2.8       # [4.10] centro foro dai due bordi (bordo foro a ~0,8 dai bordi del PCB)
SH_CUT_W = 18.0       # larghezza dei fori nella parete per Type-C e tasto

# ===================== BATTERIA 18650 =====================
BAT_D = 18.0          # [5.1]
BAT_L = 65.0          # [5.2]

# ===================== ESP32 38 pin =====================
ESP_L = 49.0          # [6.1] PCB: lunghezza
ESP_W = 25.0          # [6.2] PCB: larghezza (misurato 2026-12-10)
ESP_T = 1.6           # [6.3] PCB: spessore
ESP_ROW = 20.0        # [6.4] file di pin: interasse (misurato)
ESP_PINS = 19         # pin per fila
ESP_PIN_TAIL = 2.0    # [6.5] code dei pin sotto il PCB
ESP_HDR_H = 2.5       # [6.6] pettine plastico sopra il PCB (pin totali 9,5 dal PCB: il Dupont copre il resto)
ESP_WROOM = (18.0, 25.5, 3.2)  # [6.7] modulo WROOM: larghezza, lunghezza, altezza
ESP_COMP_H = 2.0      # altri componenti: altezza
ESP_USB = (9.0, 1.5, 3.2, 7.5)  # [6.8] presa USB: larghezza, sporgenza oltre il PCB, altezza, lunghezza

# ===================== DISPLAY 2.4" ILI9341 =====================
# Coordinate locali: x lungo il lato lungo (0 = centro PCB, pettine verso +x), z sul lato corto (0 = centro PCB).
DSP_PCB = (77.0, 42.0, 1.6)     # [7.1] PCB: lunghezza, larghezza, spessore (misurato 2026-12-10)
DSP_GLASS_L = 59.0              # [7.2] vetro: lunghezza
DSP_GLASS_W = 42.0              # [7.2] vetro: larghezza
DSP_GLASS = 3.7                 # [7.2] vetro: spessore (modulo LCD compreso)
DSP_GLASS_OFF = 12.5            # [7.4] vetro: distanza dal bordo PCB opposto al pettine (77 - 59 - 5,5 misurati dal lato pettine)
DSP_ACT = (50.0, 38.0)          # [7.5] area visibile: lunghezza, larghezza
DSP_ACT_OFF = 1.65              # [7.6] area visibile: centro rispetto al centro PCB (lungo x): centro vetro +3,5, area attiva -1,85 dal centro vetro
DSP_PIN_EDGE = 2.77             # [7.7] pettine: distanza dal bordo PCB (lato pettine)
DSP_PIN_LEN = 35.6              # [7.7] pettine: lunghezza (14 pin)
DSP_PIN_Z0 = -18.4              # [7.7] pettine: inizio lungo z
DSP_PIN_OUT = 10.0              # [7.7] pin: lunghezza oltre il PCB (misurato ~10)
DSP_SD = (-25.0, 5.0, 16.0, 3.0)  # [7.8] slot SD: x da, x a, larghezza lungo z (dal bordo inferiore), altezza
DSP_BACK_H = 2.0                # [7.10] componenti sul retro: altezza

# ===================== RADAR LD2450 =====================
RD = (15.0, 44.0, 1.3)          # [8.2] PCB: larghezza, lunghezza, spessore (44 x 15 misurato)
RD_FRONT_H = 1.05               # [8.3] componenti lato antenne
RD_BACK_H = 1.25                # [8.4] componenti lato retro
RD_PLUG_OUT = 7.25              # [8.6] non usato: niente presa laterale, i cavi sono sui pin perpendicolari
RD_PIN = 5.0                    # [8.6] pin perpendicolari al retro: sporgenza (misurato 2026-12-10)

# ===================== MPU-6050 (GY-521) =====================
MPU = (20.0, 15.0, 1.6)         # [9.1] PCB: lunghezza, larghezza, spessore (misurato 2026-12-10)
MPU_COMP_H = 2.1                # componenti sopra il PCB
MPU_PIN_H = 2.5                 # [9.3] distacco PCB - breadboard (pettine)
MPU_HOLE = 11.5                 # [9.4] 2 fori di fissaggio diam. 3: distanza tra i centri (misurato 2026-12-10)
MPU_HOLE_E = 2.5                # centro foro dal bordo lungo opposto al pettine (stima)

# ===================== BREADBOARD =====================
BB = (45.0, 33.5, 9.0)          # [10.1] lunghezza, larghezza, altezza (45 x 33,5 misurati, altezza da datasheet)

# ===================== CAVO USB =====================
USBA_HEAD = (15.2, 9.2, 8.5)    # [11.1] testa USB-A a gomito: larghezza, sporgenza, altezza (misurato: 11 dal bordo PCB = 1 presa + 0,8 + 9,2)
USBC_HEAD = (9.0, 10.0, 4.0)    # [11.2] testa USB-C: larghezza, lunghezza, spessore
CABLE_T = 1.0                   # [11.3] cavo piatto: spessore

# ===================== DUPONT =====================
DUPONT_H = 14.0                 # connettore femmina innestato: altezza oltre il pettine
