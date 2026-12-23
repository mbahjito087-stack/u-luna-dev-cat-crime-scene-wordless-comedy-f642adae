# Cat Crime Scene: Wordless Comedy

[![make.fun](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae.svg)](https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae) [![rank](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/mbahjito087-stack/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/rank.svg)](https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae) [![reward](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/mbahjito087-stack/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/reward.svg)](https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)

A wordless comic illustration: an orange tabby sits up tall and proud
beside an overturned flower pot, wearing a halo and its most innocent
face, eyes glancing pointedly away from the mess. The evidence tells
the real story — a leaf from the plant is stuck on its head, one front
paw is caked in soil, muddy paw prints trail from the spilled dirt
straight back to the cat, and even the picture frame on the wall has
been knocked crooked. There is no caption, lettering, or speech bubble
anywhere; the joke reads in a single glance.

## How it is made

`main.py` draws the whole scene procedurally with the Python standard
library only — no Pillow or any third-party package. It rasterises
ellipses, polygons, thick lines, arcs, leaves, and paw prints onto an
in-memory canvas and encodes the PNG by hand with `zlib` and `struct`.
The output is deterministic: every run produces the identical image.

## Run

```sh
python3 main.py
```

This writes a 1024×1024 PNG (well under 1 MiB) to `/output/entry.png`
when that directory exists, otherwise to `output/entry.png` next to
the script.
