# Foods: rules and review

The pet eats five foods a day. They should be the place's most famous tastes, drawn so anyone who's eaten them recognises them.
Bobo's set (`assets/reference/bobo-foods.png`) is the **minimum**. Several of Bobo's foods are plain, like the 2-colour pineapple cake, so aim higher.

## The five slots (never change the ids)
| Slot `id` | Key | Daily max | What goes here |
|---|---|---|---|
| `coffee` | `c` | 2 | Coffee. Restyle it if the local coffee looks different, like a Vietnamese phin, Turkish cezve, Italian espresso cup or Japanese can coffee |
| `boba` | `b` | 2 | **The signature local drink**, the one visitors queue for: egg coffee, mango lassi, matcha latte, Thai iced tea, horchata. It fills the second meter |
| `xlb` | `x` | 3 | Local dish 1: a famous street snack or small bite |
| `noodles` | `n` | 2 | Local dish 2: a famous main, like a bowl, plate or grill |
| `sweet` | `s` | 3 | A famous local sweet or pastry |

## 1. Choose the foods (research first)
1. Search the web if you can, for example "<country> most famous dishes", "<city> must-eat" and "<country> famous drink".
2. Pick foods that are:
   - **iconic:** on every food list for that place
   - **visually different from each other:** no three soups or three dumplings. Mix shapes, like a bowl, a handheld, a cup, a skewer or a pastry
   - **drawable small:** a clear shape and colours, like banh mi's baguette or pho's bowl and herbs
3. Prefer foods on the traveller's plan if any are mentioned.
4. Write them in `work/foods.md` as: slot / food / local name + pronunciation / what makes it recognisable (shape, colours, garnish).

## 2. Where each food appears (update all of them)
| Place | Code | What to do |
|---|---|---|
| Name, local name, lines | `FOODS` entries `n`, `zh`, `say`, `full` (`px` isn't drawn any more: leave it) | `zh` is local script + pronunciation, or for English-speaking places, the local nickname. `say` is a happy line while eating; `full` is the line at the daily max |
| Eating, beside the character | `hdAnim(Q,kind,k,cx,base)` blocks `coffee`, `xlb`, `noodles`, `sweet` and `boba` | The food is drawn at `x = cx+14`, standing on `base`. `k` is the frame (0–26). **It must be clearly visible from the first frame and get smaller as it's eaten**: bites out of the side, a drink level dropping, items disappearing. Steam or crumbs are nice extras |
| Signature drink with Bobo's straw | `DRINK_VIA_STRAW` | `true` only if the new character has its own straw, like Bobo: pearls then also go up the straw. Otherwise `false`. The drink is always drawn beside the character. Bobo's base already has a cup version to restyle |
| Feed menu icon | `hdProp` blocks `coffee`, `boba`, `steamer` (xlb), `noodles`, `cake` (sweet) | The same food as a 10–14 px icon, smaller than the eating art (10–20 px): redraw it, don't reuse it. Keep these prop names |
| Meters at the top | `HD_GLY` `coffee`, `boba`, `food` | 6×6 glyphs. Redraw `boba` as the signature drink and `food` as a generic local plate or bowl |
| Heart badge after eating | `hdBadge` glyph dict `g` | One 4×3 glyph per food id |
| Food questions | `qList()` "Coffee time? ☕" and the snack emoji 🥟 / 🍍 | Reword and swap them for the new foods. The evening treat and hungry asks use the food names by themselves |
| Empty cups and plates on the floor | `hdLitter` (marked `REMIX:`) | Bobo's are boba cups with red straws. Redraw them as the new foods' empties, like a coffee cup, a sardine plate or a pastry paper |
| Lines mentioning food | `idleLines()` ("boba?", "xiaolongbao?", "Full of pearls") and `pet()` ("is that a boba I smell?", "Not the pearls!") | Reword them for the new foods |

## 3. Drawing rules
- **Real colours** of the dish, from `style.md` where possible.
- **At least 3 colours,** plus a dark edge: a 1 px `#2b1a10` outline or a clearly darker bottom or right side, with light from the top left.
- **Size:** 10–20 px wide and 8–15 px tall beside the character. Bowls and plates are wider; drinks are taller.
- **The famous detail is the point:** pho's herbs and lime, banh mi's split baguette with filling, a croissant's curve, sushi's rice and fish, a lassi's tall glass.
- **Container plus food:** show the bowl, cup, plate, paper or stick it comes in. That's often what makes it recognisable.

## 4. Automatic checks (`render.py check`)
- **FAIL** if a food isn't drawn while eating (fewer than 60 pixels at the first frame), its menu icon is missing, it has no heart-badge glyph, or it's missing `zh`, `say` or `full`.
- **WARN** if a food uses fewer than 3 colours, or almost nothing is left half way through eating.

## 5. Self-review before the looks picture
1. Run `python3 scripts/render.py foods work/pet/index.html work/foods.png`. This shows each food big: first bite, half way, and menu icon.
2. Compare it with `assets/reference/bobo-foods.png`, then score each food **pass** or **redo**:

   | Test | Pass when |
   |---|---|
   | Famous | It's on every must-eat list for the place |
   | Recognisable | Someone who's eaten it would name it from the picture |
   | Different | It doesn't look like another of the five |
   | Eating | It's visible from the first bite and gets smaller as it's eaten |
   | Style | 3+ colours, a dark edge, light from the top left, at least as detailed as Bobo's best (noodles, xiao long bao) |
   | Everywhere | The menu icon, meter glyph, badge, emoji and lines all match |

3. Redraw every **redo**, then render again.

The traveller approves foods as part of the looks picture. `looksSheet()` shows a close-up of each food, eating at the start and half way, the feed menu, full meters and the heart badges.
