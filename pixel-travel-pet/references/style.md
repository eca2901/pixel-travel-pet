# Bobo pixel style sheet

The goal is that a new pet looks like Bobo's sibling. When in doubt, open `assets/reference/bobo-looks.png` and match it.

## Canvas
- The main screen is a **128×92** canvas. Art is drawn with `Q(x, y, w, h, colour, alpha)`, where 1 unit is 1 pixel. Shown scaled up with `image-rendering: pixelated`.
- The sky has 6 bands, each 13 px tall. The ground starts at **y = 76** with a 2-row highlight. The character stands at x≈48, base 82.
- The basket sits at x 104, y 80. The weather badge is top right, from x 101. The meters and bell are top left. Leave these areas uncluttered.

## Core colours (`HD_*` and `COL`)
| Use | Hex |
|---|---|
| Outline / darkest | `#2b1a10` (`HD_K`) |
| Warm white | `#fffaf0` (`HD_W`) |
| Red | `#e5304a` (`HD_R`), darker `#a81b2e` |
| Yellow / lights | `#ffd34a` (`HD_Y`), pale `#fff4b0`, `#ffe08a` |
| Pink cheeks | `#ff8aa0`, tongue `#ff6b81`, mouth `#7a1222` |
| Browns | `#8a5a3a`, `#5a3a24`, `#3a2214`, `#b5713d`, `#c9a27a` |
| Tan (Bobo body) | `#d9a46a`, top `#f0c890`, light `#e6b885`, shade `#c48f58` |
| Orange | `#f28c28`, `#ff8e6e` |
| Sky blue | `#6ec3ff`, `#a8dcff` |
| Greens | `#5fae4a`, `#9be26a`, `#3f8a36`; night `#2f5a3a`, `#3e7a4a`, `#24482e` |
| City blues (buildings) | day `#8a9cc8`, `#7286b4`, `#c2d0ee`; night `#4a5b85`, `#3c4b73`, `#56689a` |
| Lilac, cream, grey | `#c89bff`, `#f3e3c3`, `#9aa6c8` |
| Suitcase (fixed) | `#e8c46a`, highlight `#f6dd94`, shade `#b9933a` |

Sky colours come from `hdSky` (day, dawn, sunset, night). Don't change them.

## Rules for all new art
1. **A 1 px `#2b1a10` outline** on characters, food, props and souvenirs. Scenery buildings don't need outlines; they use darker tones.
2. **Light from the top left:** one lighter row on top and a darker row or strip on the right and bottom.
3. **Few colours per object:** 3–5 for props and souvenirs, 6–8 for the character. Reuse the palette above. Add a new hex only for a truly local colour, like a flag or a famous building's colour.
4. **Night versions:** every scene takes `night` (true/false). At night, darken buildings to the night tones and light windows with `HD_Y` (`lit`). Add one glowing feature, such as lanterns, a lit tower or a moonlit river.
5. **Landmarks to the right side** (x 60–127) and small bits at the far left. Keep x 30–66 above the ground clear for the character.
6. **A famous hero landmark per scene,** big, with real structure and 3+ shades, plus a setting layer (water, street, hills or skyline). Simplify the detail, never the famous shape. See `backgrounds.md`.
7. **No text in the art,** except tiny pixel signs of 1–3 letters.
8. **Animate gently, if at all,** with `fr`: twinkle, bob, steam. Use `(fr>>3)%2` style toggles.
9. **Size guide:** souvenirs are 8 wide or fewer and 5–8 tall. Food is 10–20 px wide. Props are 5–12 px.

## Scene checklist for each city
The full rules, landmark research and self-review are in `backgrounds.md`. In short:
- Daytime landmark or landmarks, plus a bit of local colour: a tree type, a river, lanterns, a market stall.
- A night variant with lit windows and one glow.
- Nothing covering the character's spot.
- The lookbook (`looksSheet`) lists the city by day and by night.
