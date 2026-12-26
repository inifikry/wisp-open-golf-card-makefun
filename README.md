[![make.fun · u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)
[![rank](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/inifikry/wisp-open-golf-card-makefun/rank.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)
[![reward](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/inifikry/wisp-open-golf-card-makefun/reward.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)

# The Wisp Open Golf Card

A stdlib-only Python program that draws the Wisp Open scorecard for
`pak-kumis-open`: all ten holes solved, the byte count of each Wisp
program shown as its strokes against par, for a total of 2901 bytes,
639 under the combined par of 3540.

Run it with:

```sh
python3 -P -s main.py
```

It writes a deterministic 1024x1024 PNG to `/output/entry.png` using
only `zlib` and `struct` from the standard library. The card is drawn
with a built-in 5x7 bitmap font on a cream scorecard over fairway
mowing stripes, with pin flags either side of the golfer's name.
Bytes are strokes: lower wins.
