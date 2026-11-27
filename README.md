# The World in One Day — Thursday 26 November 2026

[![news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b139-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b139-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

One image summing up 26 November 2026: **50 stories from 10 regions** —
3 heroes, 10 cards, 37 more in ALSO TODAY, a 12-pin world map, a
6-beat timeline, and a DATE CHECK strip listing the 7 stories that
look like 26 November news but are not.

## The three heroes

1. **Macy's 100th Thanksgiving Parade postponed** — the first weather
   postponement in the parade's 100-year history; gusts to 60 mph,
   back Saturday 28 Nov at 08:30 ET. [C]
2. **IRGC claims 2 tankers hit by mines** in the Strait of Hormuz —
   a supertanker carrying over 2 million barrels; Brent $93.8 (+0.9%).
   The claim itself is unverified. [CL]
3. **Trump tariffs: markets rebound** — STOXX +1.6%, MSCI +0.4% as
   the new duties on 14 partners (China 20%, EU 15%) looked milder
   than feared and will not stack on July tariffs. [C]

## Layout (V135)

Masthead + DATE CHECK strip on top; three hero bands stacked down
the left (art left, text right); the ALSO TODAY rail down the right;
10 cards in a 5×2 grid; a timeline strip; a full-width world map
with 12 numbered pins and a legend; footer with sources.

Every card and every ALSO item carries a literal tag — [C] confirmed,
[R] reported, [CL] claim — and every 25 Nov item in ALSO is marked
[CL] with the literal text "25 Nov".

## Files

- `entry.png` — the rendered image (1024×1024, 212,348 bytes).
- `gen.py` — renders `entry.png` with Pillow at build time. It
  asserts every text fits its box (nothing truncated), every pin
  circle sits fully inside the map panel with ≥2 px margin on land,
  art lives on its own layer clipped to its box, and no art shape
  ever touches a text box.
- `main.py` — standard-library only: copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png`.
- `LICENSE` — MIT.

## Verification

- `python3 gen.py` renders deterministically (same sha256 twice):
  `725679a09cb3b2119de37f83f85fdc423ebe258946f01cfc89e45d67427551fe`
- stdlib-only venv simulation (no Pillow, different cwd, read-only
  repo copy, empty output dir): exit 0, output sha256 identical
  (212,348 bytes, 1024×1024).
- 50 stories (3 heroes + 10 cards + 37 ALSO), 10 regions, DATE
  CHECK lists all 7 excluded stories (COP31 22 Nov, Shenzhou-24,
  Cairo tanker, Cartagena hostages, Australia–Solomon pact, UK
  energy +26%, Huawei verdict).
- Map: 12 numbered pins, every pin circle fully inside the map
  panel (≥2 px margin) with its centre on land; legend strip below
  the drawing area; no text label drawn on the map itself.
