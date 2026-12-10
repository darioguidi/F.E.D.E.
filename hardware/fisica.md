# F.E.D.E. - analisi fisica

Generato da `hardware/cad/fisica.py` dagli STL di `preview/modello/`. Masse componenti: valori tipici (dizionario `MASSE` in cima allo script, da correggere pesando). PLA 1.24 g/cm3 al 90% di riempimento (stima).

**VERDETTO: OK, con 2 attenzioni** - baricentro 23.4 mm dietro l'asse ruote, ruotino con il 48% del peso: da fermo e in marcia normale e' stabile.

1. **Frenata brusca**: oltre 3.86 m/s2 si impenna in avanti sul muso. Da 0.36 m/s vuol dire fermarsi in meno di 93 ms: un FS90R portato di colpo a stop ci riesce. Rampa la velocita' nel firmware (>= 140 ms da max a 0).
2. **Aderenza**: le ruote motrici portano solo il 52% del peso: in salita col muso a monte slittano oltre ~11 gradi, accelerazione max 1.95 m/s2. Non serve zavorra; se servisse piu' spinta, spostare peso verso l'asse ruote, non dietro.

## Masse e baricentri

| Pezzo | Fonte | Vol. STL cm3 | Massa g | x | y | z |
|---|---|---:|---:|---:|---:|---:|
| FEDE_blocco2_testa | PLA | 142.8 | 159.4 | 54.4 | 64.3 | 69.7 |
| FEDE_blocco1_base | PLA | 71.9 | 80.2 | 53.6 | 68.3 | 33.7 |
| shield_18650 | datasheet | 31.8 | 66.0 | 90.3 | 71.5 | 40.7 |
| FEDE_tettuccio | PLA | 37.7 | 42.0 | 62.3 | 67.5 | 121.7 |
| display | datasheet | 21.5 | 35.0 | 15.7 | 83.0 | 86.9 |
| ruotino | datasheet | 33.4 | 30.0 | 85.0 | 67.5 | 16.5 |
| breadboard_cavi | datasheet | 24.1 | 15.0 | 68.5 | 109.8 | 77.6 |
| ruota_sx | datasheet | 19.6 | 10.0 | 36.0 | -11.9 | 30.0 |
| ruota_dx | datasheet | 19.6 | 10.0 | 36.0 | 146.9 | 30.0 |
| esp32 | datasheet | 8.6 | 10.0 | 88.0 | 57.7 | 67.5 |
| servo_sx | datasheet | 6.7 | 9.0 | 40.4 | 7.4 | 30.0 |
| servo_dx | datasheet | 6.7 | 9.0 | 40.4 | 127.6 | 30.0 |
| breadboard | datasheet | 13.6 | 6.0 | 68.5 | 109.8 | 63.1 |
| spina_usbc | datasheet | 0.4 | 5.0 | 88.0 | 26.0 | 61.5 |
| spina_usba | datasheet | 1.4 | 5.0 | 91.3 | 13.2 | 38.7 |
| viti | stima | 0.0 | 5.0 | 55.3 | 65.9 | 67.2 |
| radar_LD2450 | datasheet | 4.6 | 3.0 | 22.5 | 26.2 | 99.3 |
| mpu6050 | datasheet | 1.4 | 2.0 | 61.8 | 16.0 | 68.0 |
| shield_typec | datasheet | 0.2 | 0.0 | 101.5 | 95.3 | 30.4 |
| **Totale** | | | **502** | **59.4** | **68.4** | **59.4** |

Pezzi stampati: 282 g. Componenti: 220 g. Peso 4.92 N. Centro larghezza = 67.5 mm.

## Appoggi e carichi (statica)

| Appoggio | x | y | Carico N | g equiv. | % |
|---|---:|---:|---:|---:|---:|
| ruota sx | 36.0 | -11.9 | 1.263 | 129 | 26 |
| ruota dx | 36.0 | 146.9 | 1.316 | 134 | 27 |
| ruotino | 85.1 | 67.5 | 2.342 | 239 | 48 |
| somma | | | 4.921 | 502 | 100 |

Passo ruote-ruotino L = 49.1 mm, carreggiata 158.8 mm. Somma carichi = peso (verificato).

## Ribaltamento

| Direzione | Margine mm | Inclinazione max | Accelerazione limite |
|---|---:|---:|---:|
| Avanti (sul muso, sopra l'asse ruote) | 23.4 | 21.5 gradi | frenata 3.86 m/s2 (0.39 g) |
| Indietro (sopra il ruotino) | 25.7 | 23.4 gradi | accelerazione 4.25 m/s2 (0.43 g) |
| Laterale (linea ruota-ruotino) | 21.4 | 19.8 gradi | curva 3.54 m/s2 |

Altezza baricentro h = 59.4 mm. Inclinazione max = atan(margine / h). Avanti = robot rivolto in discesa o frenata in marcia avanti (anche partenza in retromarcia).

## Movimento (FS90R a 5 V)

| Grandezza | Valore |
|---|---|
| Velocita' max (110 rpm a 4,8 V / ~115 rpm a 5 V) | 0.35 / 0.36 m/s |
| Coppia stallo per servo | 12.7 N cm (1.3 kg cm) |
| Spinta a terra 2 ruote: stallo / utile (50%) | 8.50 / 4.25 N |
| Resistenza rotolamento in piano | 0.098 N |
| Accelerazione max dai motori (stallo) | 16.7 m/s2 |
| Accelerazione max per aderenza (mu 0.7) | 1.95 m/s2 |
| Accelerazione max prima dell'impennata | 4.25 m/s2 |
| Frenata max prima di cadere sul muso | 3.86 m/s2 |
| Frenata max per aderenza | 23.53 m/s2 |

Accelerazione reale limitata a 1.95 m/s2, frenata a 3.86 m/s2 (da 0 a 0.36 m/s in 185 ms; stop in 93 ms, 17 mm). Lo stop brusco del servo e' piu' rapido: rampa la velocita' nel firmware.

## Pendenze (muso in salita)

| Pendenza | Forza richiesta N | Coppia/ruota N cm | % stallo | Carico ruote N | Aderenza ok | Carico ruote in retro N | Aderenza ok |
|---|---:|---:|---:|---:|---|---:|---|
| 0 gradi | 0.098 | 0.15 | 1 | 2.58 | si | 2.58 | si |
| 5 gradi | 0.527 | 0.79 | 6 | 2.05 | si | 3.09 | si |
| 10 gradi | 0.952 | 1.43 | 11 | 1.51 | si | 3.57 | si |
| 15 gradi | 1.369 | 2.05 | 16 | 0.95 | NO | 4.03 | si |
| 20 gradi | 1.776 | 2.66 | 21 | 0.39 | NO | 4.46 | si |

Pendenza max per aderenza: 10.7 gradi col muso a monte, 66.3 in retromarcia, ma in retromarcia si ribalta sulle ruote oltre 21.5. I motori bastano ovunque (<25% dello stallo).
In discesa col muso in avanti cade oltre 21 gradi (tabella ribaltamento). 'Retro' = salita in retromarcia (ruotino a monte).

## Correzioni

Nessuna zavorra necessaria. Firmware: rampe di accelerazione/frenata (max ~2 m/s2). Se il peso reale del PLA e' minore (meno riempimento) il baricentro si sposta verso lo shield: ricontrollare dopo aver pesato.
