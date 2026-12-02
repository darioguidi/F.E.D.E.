# F.E.D.E. - Scheda misure dei componenti reali

Compila la colonna **Misurato** con il calibro, in mm.
- Misura ogni quota 2-3 volte e scrivi il valore **massimo**.
- Se una quota non si riesce a prendere, scrivi `?` e una nota.
- Una foto dall'alto e una di lato per componente, con il calibro o un righello accanto, aiutano molto.
- La colonna **Script** e' il valore usato oggi, preso da datasheet, modelli o annunci, non dai pezzi reali.
- Le misure vanno poi copiate in `cad/misure.py` (stesso numero tra parentesi quadre) e il telaio si rigenera con `python hardware/cad/fede_telaio.py`.

## 1. Servo (misurane 2)
I servo reali sono blu con la testina bianca (probabile clone SG90 360), non FS90R: le quote dello script vengono dal FS90R.
Servo appoggiato sul tavolo, albero verso l'alto. Riferimento: il **sotto delle alette** (faccia verso il fondo del servo).

| # | Quota | Script | Misurato |
|---|---|---|---|
| 1.1 | Corpo: lunghezza (lato lungo, senza alette) | 23,2 | |
| 1.2 | Corpo: larghezza | 12,5 | |
| 1.3 | Corpo: altezza dal fondo al **sotto** delle alette | 16,7 | |
| 1.4 | Alette: lunghezza totale da punta a punta | 32,6 | |
| 1.5 | Alette: spessore | 2,5 | |
| 1.6 | Fori alette: interasse (centro-centro) | 27-27,7 | |
| 1.7 | Fori alette: diametro (o larghezza asola) | 1,6 (vite M2) | |
| 1.8 | Albero: distanza dal centro del corpo | 5,2 | |
| 1.9a | Altezza dal sotto delle alette alla cima della torretta (dove appoggia la ruota) | 10,0 | |
| 1.9 | Altezza dal sotto delle alette alla punta dell'albero / testina bianca | 13,0 | |
| 1.11 | Torretta: diametro; albero: diametro | 11,8; 4,6 | |
| 1.10 | Uscita cavo: su quale lato e a che altezza dal fondo | - | |

## 2. Ruota

| # | Quota | Script | Misurato |
|---|---|---|---|
| 2.1 | Diametro esterno, gomma compresa | 56 | |
| 2.2 | Larghezza battistrada | 8 | |
| 2.3 | Foro del mozzo: diametro e profondita' | 5,2; 4,5 | |

## 3. Ruotino CY-15A

| # | Quota | Script | Misurato |
|---|---|---|---|
| 3.1 | Base: lunghezza x larghezza x altezza corpo | 50 x 33 x 17 | |
| 3.2 | Fori di fissaggio: interasse | 40 | |
| 3.3 | Fori di fissaggio: diametro | viti M3 | |
| 3.5 | Sfera: diametro | 15,9 | |
| 3.4 | Altezza totale da terra (sfera) alla faccia di appoggio | 20 | |

## 4. Shield 18650 (con batteria inserita)
Shield con la presa USB-A a sinistra, vista dall'alto.

| # | Quota | Script | Misurato |
|---|---|---|---|
| 4.1 | PCB: lunghezza | 99,3 | |
| 4.2 | PCB: larghezza; larghezza massima con i componenti che sporgono | 29,3; 30,9 | |
| 4.3 | PCB: spessore | 1,6 | |
| 4.4 | Altezza massima sotto il PCB (componenti, presa Type-C) | 3 | |
| 4.5 | Altezza massima dal **sotto** del PCB (batteria compresa) | 20,25 | |
| 4.6 | Presa Type-C: da/a (mm dal bordo lato USB-A) | 70,4-80,2 | |
| 4.7 | Presa Type-C: sopra o sotto il PCB? profondita' dal bordo, altezza, sporgenza | sotto; 7,3; 3,2; 0,5 | |
| 4.8 | Pulsante: da/a (mm dal bordo lato USB-A) e su quale lato | 7-15 | |
| 4.9 | Presa USB-A: larghezza, altezza, sporgenza dal bordo, centro dal bordo lato Type-C | 12,5; 5,6; 5,1; 13,6 | |
| 4.10 | Fori di fissaggio: presenti? posizione e diametro | nessuno (binari) | |
| 4.12 | Interruttore di accensione: tipo, posizione lungo il PCB, su quale lato | 8,9-17,9, lato opposto Type-C | |
| 4.13 | Batteria: centro dal bordo lato Type-C; centro dal bordo lato USB-A | 14,65; 53,2 | |
| 4.11 | Tipo di presa di ricarica: Type-C o Micro USB? | Type-C | |

## 5. Batteria 18650

| # | Quota | Script | Misurato |
|---|---|---|---|
| 5.1 | Diametro | 18 | |
| 5.2 | Lunghezza | 65 | |

## 6. ESP32 38 pin

| # | Quota | Script | Misurato |
|---|---|---|---|
| 6.1 | PCB: lunghezza | 49 | |
| 6.2 | PCB: larghezza | 28 | |
| 6.3 | PCB: spessore | 1,6 | |
| 6.4 | File di pin: interasse (centro-centro) | 22,86 | |
| 6.5 | Pin: sporgenza sotto il PCB (lato corto) | 2 | |
| 6.6 | Pettine plastico + pin lato lungo: altezza sopra il PCB | 2,5 + pin | |
| 6.7 | Modulo WROOM: lunghezza, larghezza, altezza | 25,5 x 18 x 3,2 | |
| 6.8 | Presa USB: tipo (Type-C / Micro) e sporgenza oltre il PCB | Type-C, 1,5 | |
| 6.9 | Pulsanti BOOT/EN: posizione e altezza | non modellati | |

## 7. Display 2.4" ILI9341 touch

| # | Quota | Script | Misurato |
|---|---|---|---|
| 7.1 | PCB: lunghezza x larghezza x spessore | 77,1 x 42,7 x 1,6 | |
| 7.2 | Vetro: lunghezza x larghezza x spessore | 60,3 x 42,2 x 3,7 | |
| 7.3 | Vetro: distanza dal bordo PCB lato pettine | 9,9 | |
| 7.4 | Vetro: distanza dal bordo PCB opposto al pettine | 6,9 | |
| 7.5 | Area visibile (pixel accesi): lunghezza x larghezza | ~50 x 37 | |
| 7.6 | Area visibile: distanza dai bordi del vetro (4 lati) | centro 3,25 verso il lato opposto al pettine | |
| 7.7 | Pettine 14 pin: dritto o a 90 gradi? Lunghezza pin oltre il PCB | dritto, 8,5 | |
| 7.8 | Slot SD: c'e'? posizione e sporgenza | si, stima | |
| 7.9 | Fori di fissaggio: interasse e diametro | non usati (guide) | |
| 7.10 | Componenti sul retro: altezza massima | 2 | |
| 7.11 | Chip scritto sul retro (ILI9341 / ST7789 / ST7796...) | ILI9341 | |

## 8. Radar

| # | Quota | Script | Misurato |
|---|---|---|---|
| 8.1 | Modello scritto sul PCB (LD2450 / LD2410C / RCWL-0516) | LD2450 | |
| 8.2 | PCB: lunghezza x larghezza x spessore | 44 x 15 x 1,3 | |
| 8.3 | Componenti lato antenne: altezza | 1,05 | |
| 8.4 | Componenti lato retro: altezza | 1,25 | |
| 8.5 | Connettore: tipo, posizione e direzione del cavo | 1,5 mm 4 pin, lato corto | |
| 8.6 | Spina del cavo inserita: sporgenza totale | ~7 | |
| 8.7 | Fori di fissaggio: presenti? interasse e diametro | non usati (guide) | |

## 9. MPU-6050 (GY-521)

| # | Quota | Script | Misurato |
|---|---|---|---|
| 9.1 | PCB: lunghezza x larghezza | 21 x 16 | |
| 9.2 | Pin: dritti o a 90 gradi? | dritti | |
| 9.3 | Distanza tra breadboard e sotto del PCB, innestato | 2,5 | |

## 10. Mini breadboard

| # | Quota | Script | Misurato |
|---|---|---|---|
| 10.1 | Lunghezza x larghezza x altezza | 47,5 x 35 x 9 | |

## 11. Cavo USB a gomito

| # | Quota | Script | Misurato |
|---|---|---|---|
| 11.1 | Testa USB-A: larghezza x sporgenza dopo l'innesto x altezza | 15,2 x 6 x 8,5 | |
| 11.2 | Testa USB-C: larghezza x spessore x lunghezza | 9 x 4 x 10 | |
| 11.3 | Cavo: piatto o tondo? larghezza x spessore | piatto, ~12 x 1 | |
| 11.4 | Lunghezza totale | 10 cm | |

## 12. Stampa (per il problema del corpo centrale)

| # | Domanda | Risposta |
|---|---|---|
| 12.1 | Stampante e dimensione del piatto | |
| 12.2 | Materiale (PLA, PETG...) e ugello | |
| 12.3 | Slicer | |
| 12.4 | Pezzo che ha dato problemi (base / testa / tettuccio) | |
| 12.5 | Cosa e' successo (distacco, sporgenze cadute, supporti, deformazione...) | |
| 12.6 | Orientamento usato sul piatto e supporti si/no | |
