# The World in One Picture — Friday 27 November 2026

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/c/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/Nia-Le1908/news-image-20261127/rank.svg)](https://make.fun/c/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/Nia-Le1908/news-image-20261127/reward.svg)](https://make.fun/c/news-image-20261127)

A make.fun `news-image-20261127` entry: one 1024×1024 editorial image that
sums up one day's news, drawn entirely in code. No network, no fonts, no
image files — `main.py` (Python 3.13 standard library only) draws every
pixel and every letter with a hand-built 5×7 bitmap font, then writes a
deterministic PNG with its own minimal encoder (zlib + struct, filter 0).

## Run

```sh
python3 main.py            # writes entry.png to /output (or $MAKEFUN_OUTPUT_DIR)
```

Run it twice and the two files are byte-identical. Output: 1024×1024 PNG,
~23 KiB (limit 1 MiB).

## The six stories (all reported Friday 27 November 2026)

1. **Gulf war widens** — Trump claims "victory at hand" and offers Tehran a
   deal; Iran denies the Kuwait drone attack that killed two Italian
   Rheinmetall technicians; two tankers hit mines and burn in the Strait of
   Hormuz; Brent crude nears $97. Sources: Al Jazeera, Reuters, WSJ, Dawn,
   Times Now.
2. **Storm wrecks Thanksgiving** — 724,000+ without power, 400+ flights
   cancelled (2,000+ delayed); Macy's parade postponed for the first time in
   its 100-year history. Sources: NDTV, WSJ, CNN.
3. **Kyiv braces for new mass strike** — Zelensky warns of a new mass Russian
   strike on the power grid; overnight ballistic missiles and 113 drones hit
   20 sites, 7 injured in Kyiv. Sources: Reuters, Times Now.
4. **Europe picks new ECB chief** — Spain's Pablo Hernández de Cos succeeds
   Lagarde in February, the first Spaniard to lead the bank. Sources:
   Le Monde, Reuters, CNN, WSJ.
5. **164 freed from cyber slavery** — Delhi police bust an international
   cyber-slavery racket and rescue 164 Indonesians and Malaysians forced to
   run investment scams. Sources: NDTV, Hindustan Times.
6. **Latham's fifty steadies NZ** — India vs New Zealand, 2nd Test day one in
   Christchurch; debutant Gurnoor Brar strikes. Source: NDTV.

## Layout

Masthead ("THE WORLD IN ONE PICTURE — FRIDAY 27 NOVEMBER 2026"), one wide
top story (Gulf war, with a burning tanker in the Strait of Hormuz), two
panels (US storm, Ukraine), three panels (ECB, Delhi, cricket), and a
sources footer. Every panel has a hand-drawn illustration (tanker + drone,
storm cloud + lightning, power pylon, ECB temple + euro coin, shield +
scam phones, cricket pitch) and a short text block set in the bitmap font,
all caps so nothing can garble.
