# Backgrounds: rules and review

Backgrounds are what make the pet feel like *this* trip. Each one must show a real, famous place that a local would name at a glance.
Bobo's bar (see `assets/reference/bobo-scenes.png` and `bobo-looks.png`):
- **Sydney:** Opera House sails, Harbour Bridge arch and harbour water
- **Kaohsiung:** the Dragon and Tiger pagodas on Lotus Pond
- **Taipei:** Taipei 101 plus office blocks
- **Tainan:** a red temple with swallowtail roof
- **Jiufen:** a lantern-lit old street
- **Boat:** a mangrove tunnel

## Which scenes to make
- **Home city** (shown before and after the trip). Name the scene exactly as `wxCity()` and `where()` use it.
- **Every city** in `DAYS`. The scene name must equal the `D(...)` city name.
- **Special spots:** at most 2 big moments in the plan that aren't a city, such as a bay cruise, a mountain town or a desert camp. Each gets its own scene, switched on in `where()` for that date and time.
- `Air`, `Airport` and `Business` already exist. Only recolour local bits.

## 1. Choose the landmarks (research first)
For each scene, before drawing anything:
1. **The hero landmark:** the single most iconic, postcard-famous sight, the one on fridge magnets. Search the web if you can, for example "<city> most famous landmark" or "<city> skyline icon".
   - Prefer landmarks the travellers will actually see on their plan.
   - Never invent a landmark or use a generic tower.
2. **One setting element** that tells you what kind of place it is: harbour water, a river, a beach, rice terraces, mountains, a busy street or canals.
3. **One or two small local details:** lanterns, scooters, palm trees, a cyclo, flags or a market stall.
4. Write these down in `work/scenes.md` before drawing:
   - scene: hero / setting / details / night glow

## 2. Draw the hero so it's recognisable
- **Silhouette first:** the shape that makes it famous must read in a thumbnail. Think sails, tiers, an arch, a spire, curved eaves, a dome or a pagoda roof. Exaggerate that shape and simplify the rest.
- **Big:** the hero should be about **half the screen height or more** (40–70 px tall). Put it on the right (x 60–127), or split across left and right like Sydney.
- **Real structure:** draw windows, tiers, roof edges, railings, arches or columns as repeated 1–2 px details, like Taipei 101's tier bands and windows.
- **At least 3 shades** on the hero: light face, main face and shadow side. Light comes from the top left.
- **True colours:** use the landmark's real colours (red-gold temple, white sails, grey stone), taken from `style.md`. Add a new hex only for a truly signature colour.

## 3. Build three layers
1. **Sky:** from `hdSky`, which you never draw.
2. **Setting:** the water or street band at y 60–76, the far hills, or the skyline behind the hero.
3. **Hero and details:** in front of the setting, standing on or near the ground line (y 76).

The character stands at x≈36–60. It's drawn on top of the scene, so the scene can pass behind it, but don't put the hero's most important part there.

## 4. Night is a real redesign
For every scene, the `night` version must have:
- **Lit windows or lights** in `HD_Y` / `#fff4b0` / `#ffe08a`, on the hero and the buildings
- **One glow feature:** a lit tower top, a lantern string, a floodlit temple or bridge lights
- **Reflections** in any water: short broken light dashes under the lit parts
- Darker building tones (see the night blues in `style.md`)

## 5. Automatic checks (`render.py check`)
- **FAIL** if a city or home scene covers under 12% of the screen, or uses fewer than 8 colours. That's plainer than Bobo's thinnest city: Taipei is 14% / 9. Special spots aren't measured: draw them to the same standard.
- **WARN** under 18% or under 10 colours. Most Bobo scenes are 20%+ and 12–15 colours. Treat a WARN as "add the setting layer or more structure".
- **FAIL** if the night version has fewer than 20 lit pixels.
- **FAIL** if a `DAYS` city has no scene.

## 6. Self-review before the traveller sees anything
1. Render: `python3 scripts/render.py scenes work/pet/index.html "<Home>,<City1>,<City2>,<Spot>" work/scenes.png`.
   This shows each scene big, by day and night, with its detail scores.
2. Open it next to `assets/reference/bobo-scenes.png`, then score each scene **pass** or **redo** on:

   | Test | Pass when |
   |---|---|
   | Landmark | It's the hero from `work/scenes.md`, and it's real and famous |
   | Recognisable | A local would name it from the thumbnail without the caption |
   | Detail | It's as detailed as Bobo's Sydney or Kaohsiung, with structure and 3+ shades on the hero |
   | Setting | The water, street, hills or skyline layer is present |
   | Night | Lit windows, a glow and reflections are there, and it's clearly a different picture |
   | Style | 1 px dark outlines on objects, Bobo palette, light from the top left, no text |
   | Character | The character still reads clearly on top |

3. Redraw every **redo**, then render again. Only scenes that pass every test go into the looks PNG.
4. Keep `work/scenes.md` updated with the final hero for each scene. It helps if the traveller asks for changes.
