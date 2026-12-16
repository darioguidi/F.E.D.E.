<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logo-dark.svg">
    <img src="docs/logo.svg" alt="F.E.D.E." width="600">
  </picture>
</p>

Robot da compagnia da scrivania con ESP32: occhi animati su display touch, radar di presenza, accelerometro e due ruote. Firmware Arduino e scocca stampabile in 3D, senza saldature.

![Anteprima frontale](docs/anteprima_frontale.png)

## Cosa fa
- Occhi animati che sbattono le palpebre e si guardano intorno.
- Carezza sullo schermo: occhi a cuore e una frase dolce.
- Tocco lungo: passa tra modalita' FERMO e GIRO (piccoli spostamenti casuali).
- Scossone o sollevamento: reagisce e ferma i motori.
- Radar: si addormenta se non vede nessuno, si sveglia quando ti avvicini.
- Frasi spontanee ogni 3-7 minuti.

## Struttura
| Cartella | Contenuto |
|---|---|
| [`firmware/FEDE/`](firmware/FEDE/) | Sketch Arduino (`FEDE.ino`, `config.h`, `frasi.h`) e guida a collegamenti, installazione e taratura |
| [`hardware/cad/`](hardware/cad/) | `fede_telaio.py`: genera il telaio con CadQuery; `misure.py`: quote dei componenti |
| [`hardware/misure.md`](hardware/misure.md) | Scheda delle misure da prendere sui componenti reali |
| [`hardware/stl/`](hardware/stl/) | Pezzi da stampare: base, testa, tettuccio |
| [`hardware/step/`](hardware/step/) | Gli stessi pezzi in STEP, per Fusion 360 |
| [`hardware/3mf/`](hardware/3mf/) | Progetti Bambu Studio pronti per la Bambu Lab A1 (PLA Basic, 0.20mm Standard, piatto Textured PEI), uno per pezzo |
| [`hardware/componenti.md`](hardware/componenti.md) | Lista componenti con link (AliExpress e Amazon.it) |
| [`docs/`](docs/) | Logo (`hardware/cad/genera_logo.py`) e anteprima del telaio (`hardware/cad/render_anteprima.py`) |
| [`preview/`](preview/) | Anteprima 3D del telaio aggiornato con i componenti (`fede_preview.html`, rigenerata da `fede_telaio.py`) |

## Guida rapida
1. Compra i componenti della [lista](hardware/componenti.md).
2. Stampa i 3 pezzi in [`hardware/stl/`](hardware/stl/).
3. Collega e carica il firmware seguendo [`firmware/FEDE/README.md`](firmware/FEDE/README.md).

## Stampa
Tutti i pezzi si stampano senza supporti, gia' orientati negli STL:
| Pezzo | Sul piatto |
|---|---|
| `FEDE_blocco1_base` | fondo (smusso a 45 gradi) |
| `FEDE_blocco2_testa` | incastro inferiore: il fondo scende a 45 gradi |
| `FEDE_tettuccio` | faccia superiore (STL gia' capovolto) |

Viteria: 3 viti autofilettanti M3 x 12 per fissare la testa alla base (dall'interno della testa), 2 viti M3 x 6 per il ruotino, le viti M2 dei servo.

## Rigenerare il telaio
Serve Python con `cadquery`. Le quote dei componenti sono in [`hardware/cad/misure.py`](hardware/cad/misure.py): si prendono con il calibro seguendo la scheda [`hardware/misure.md`](hardware/misure.md).

```
python hardware/cad/fede_telaio.py
```

## Licenza
[MIT](LICENSE)
