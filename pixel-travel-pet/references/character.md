# The character: contract and sketching

Bobo is a bubble-tea cup. The new character replaces `hdBobo` and **must keep its contract**, so that every outfit, prop, game, petting reaction and the lookbook work unchanged.

## The contract
```js
function hdBobo(Q, cx, base, o, fr) { ... return { left, top, w, h }; }
```
- `Q(x, y, w, h, colour, alpha?)` fills a rectangle on a 128×92 canvas. One unit is one pixel. Draw only with `Q`.
- `cx` is the horizontal centre. `base` is the y of the feet or bottom. Stand on `base` and grow upwards.
- **Footprint.** Use the same box as Bobo:
  `w = 20 + o.stage*4`, `h = 24 + o.stage*6`, `left = Math.round(cx - w/2)`, `top = base - h`, `mid = left + Math.floor(w/2)`.
  `o.stage` (0 to 3) is growth. Ears, a tail or a straw may poke out of the box by a few pixels, but the main body fills it.
- **Eyes and mouth.** Put them where Bobo has them, so shades and headphones line up:
  - `ey = top + 8 + (stage>1 ? 2 : 0)`
  - `e1 = left + 4 (+1 if stage>1)` and `e2 = left + w - 7 (-1 if stage>1)`, the left x of each eye
  - mouth at `mid - 3`, `ey + 6`
- **Faces** (`o.face`): draw all seven.
  - `ok`: open eyes, small smile
  - `happy`: ^ ^ eyes, open smile
  - `sad`: open eyes, frown, a blue tear that drips with `fr`
  - `sleep` and `nap`: closed lines, tiny mouth
  - `yawn`: closed lines, tall open mouth
  - `shy`: low small eyes, tiny mouth, big blush
  - Faces other than sleep, nap and yawn get blush cheeks at `ey + 5`, wider when `o.blush` is set or the face is `shy`.
- **Outfits.** Near the end, call:
  `hdOutfit(Q, o.fit || {}, { left, top, w, h, mid, ey, e1, e2, base }, fr);`
- **Optional extras** (keep these lines from Bobo, adjusting the colours):
  - `o.badge` → `hdBadge(Q, o.badge, left - 8, top - 16)`
  - `o.crown` → the crown block, if no head outfit
  - `o.scene === "Business"`: a seat behind and in front
  - `o.scene` for the special-spot ride: a boat, a cart, whatever fits the place
  - `o.giggle`: wiggle something, like spots, buttons or a tail
  - `o.strawDx`: sway something that sticks up, like ears, an antenna or a leaf
  - `o.pearl`: Bobo's straw sip animation. Ignore it, or show the drink level dropping.
- Return `{ left, top, w, h }`.

## Look rules (same as Bobo)
- A 1-pixel outline in `#2b1a10` around the whole body. Never use pure black.
- A flat main colour, a **2-to-4-row lighter band on top**, a 2–3 px lighter strip on the left side and a 3 px darker strip on the right side, which gives the soft light from the top left.
- Big cute face low on the body: 3×4 px eyes with one white catch-light pixel, pink `#ff8aa0` cheeks, mouth inside `#7a1222` with tongue `#ff6b81`.
- About 6–8 colours in the character itself. Take them from `style.md` where possible.
- Chunky and round-cornered: knock out single corner pixels. No anti-aliasing, gradients or thin 1 px details floating in space.
- A simple shape that reads at 128×92. Cup, bun, fruit, animal, lantern or can shapes work well. Long thin shapes, like a person or a tall bottle, don't.

## Sketching three ideas (Approval 1)
Write `work/sketches.js`:
```js
window.SKETCHES = [
  { name: 'Momo', draw: function (Q, cx, base, o, fr) { /* full contract */ } },
  { name: '...', draw: ... },
  { name: '...', draw: ... },
];
```
The shared colours `HD_K` (outline), `HD_W`, `HD_R` and `HD_Y` can be used in sketches, and so can `hdFace` and `hdExtras` (see `hdBobo` for the calls). `hdBlob(Q, x0, y0, x1, y1, inside, C)` is optional: it fills any outline you describe, with Bobo's outline and top-left light. Shape each body to its object, like Tako's tapered taco, Gela's cup with a scoop or Nata's crusty tart, with clean, smooth outlines. Sketches are shown at about 4x, so give each one the definition Bobo has: 2–3 shades, a highlight and a clear detail or two, never a plain block of colour.
Then run `python3 scripts/render.py sketches work/pet/index.html work/sketches.js work/sketches.png`.
This shows each idea six ways: happy, eating, in the rain with an umbrella, asleep at night, smallest and biggest with the crown. That shows both the faces and the outfit fit.

Make the three genuinely different, all tied to the destination:
1. **A signature drink or food** of the place, like Bobo is to Taiwan: a phin coffee filter, a croissant, a matcha cup, a pastel de nata
2. **A local animal or icon**, such as a water buffalo calf, a koala, a shiba or a gecko
3. **A local object**, such as a conical hat, a lantern, a lucky cat or a tuk-tuk

Give each a short, cute, two-syllable name like Bobo: Momo, Phin, Nata, Kiki.

Before showing them, compare against `assets/reference/bobo-sketch-example.png` and fix:
- anything that doesn't fill the footprint
- outlines that aren't 1 px dark brown
- an umbrella or eyes that sit wrong
- too many colours

## After the choice
1. Replace the whole `hdBobo` function in `work/pet/index.html` with the chosen `draw` body, keeping the name `hdBobo`. Only the body block (marked `REMIX:`) is the character: keep the `hdRide`, `hdSeatBack`, `hdFace`, `hdOutfit` and `hdExtras` calls, so the face, moods, outfits, seat, boat and crown come for free. Move the eyes with `fy` and `fx` in the box passed to `hdFace` if needed.
2. Recolour the character everywhere else it appears small: the MRT snake train head and the second-last-day souvenir (see `code-map.md` §4).
3. Restyle `hdOutfit` pieces only where they clash. Positions come from the box, so they normally fit.
