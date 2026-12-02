# F.E.D.E.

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
| [`hardware/cad/`](hardware/cad/) | `fede_telaio.py`: genera il telaio con CadQuery |
| [`hardware/stl/`](hardware/stl/) | Pezzi da stampare: base, testa, tettuccio |
| [`hardware/step/`](hardware/step/) | Gli stessi pezzi in STEP, per Fusion 360 |
| [`hardware/componenti.md`](hardware/componenti.md) | Lista componenti con link (AliExpress e Amazon.it) |
| [`docs/`](docs/) | Immagini e anteprima HTML |

## Guida rapida
1. Compra i componenti della [lista](hardware/componenti.md).
2. Stampa i 3 pezzi in [`hardware/stl/`](hardware/stl/).
3. Collega e carica il firmware seguendo [`firmware/FEDE/README.md`](firmware/FEDE/README.md).

## Rigenerare il telaio
Serve Python con `cadquery`. I modelli 3D dei componenti non sono nella repo: vanno messi in `hardware/components/`.

```
python hardware/cad/fede_telaio.py
```

## Licenza
[MIT](LICENSE)
