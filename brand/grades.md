---
a-clean: A. Clean | sat=0.95 contrast=0.25
b-warm: B. Warm | sat=0.9 contrast=0.4 shadow=0.015,0.003,-0.015 light=0.02,0.005,-0.02
c-cool: C. Cool | sat=0.6 contrast=0.45 shadow=-0.015,0.005,0.03 light=-0.03,0,0.03
d-mono-accent: D. Mono and accent | mono=1 accent=0.9 contrast=0.5
---

# Colour grades
`python3 kit/grade.py <frame>` turns each line above into `assets/luts/<brand>-<key>.cube` and mocks them all
up on the frame (`compare.png` next to it). The one used by default is `grade:` in `brand.md`.
On WSL, run it on a frame on the Windows drive, such as in `inbox/`.

Each line is `key: Label | settings`. Anything left out stays neutral.

| Setting | Neutral | What it does |
|---|---|---|
| `sat` | 1 | Overall saturation. Below 1 is calmer |
| `red` | 1 | Saturation of strong reds only, not skin |
| `blue` | 1 | Saturation of blues |
| `accent` | 0 | Pulls greens towards the `--accent` hue in `theme.css`, 0 to 1 |
| `mono` | 0 | Black and white, 0 to 1. Greens are spared, so `mono` with `accent` keeps one colour |
| `contrast` | 0 | S-curve, 0 to 1 |
| `shadow` | 0,0,0 | Red, green, blue tint in the shadows, small numbers (about ±0.03) |
| `light` | 0,0,0 | The same for the highlights |

**Chosen:** [not set yet]. A, "Clean", is the default.
