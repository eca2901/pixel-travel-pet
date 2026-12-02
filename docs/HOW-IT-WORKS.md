# How Pixel Travel Pet works

A technical tour for anyone who wants to understand, fix or extend the skill. To make a pet, see the [README](../README.md).

There are two parts:
1. **The pet:** a single HTML file that runs in any browser.
2. **The skill:** instructions plus two Python tools that let an AI turn Bobo (the original pet) into a new pet for any trip, and check that nothing broke.

---

## 1. The pet

### One file, no build step
Each pet is one self-contained `index.html`: markup, styles, the script, all the pixel art (drawn in code), the trip plan and the games. It needs no server, framework or image files. The only outside requests are:
- the Silkscreen pixel font (Google Fonts, with a fallback);
- Open-Meteo forecasts, when weather is on;
- The app's AI for typed Talk questions, only on a pet link whose app offers it to pages.

All of the script sits in one block. At the end, `window.BOBO={...}` exposes the trip data, foods, souvenirs, games, extras and flight moments, so the checks can test the pet from outside.

### Drawing: everything is pixels in code
- The screen is a 128 × 92 canvas (plus a 128 × 16 icon bar), scaled up with crisp pixels.
- Everything is drawn with one primitive, `Q(x, y, w, h, colour)`: fill a rectangle.
- **Scenes:** `hdScene(Q, name, night, fp)` has one block per place (home, each city, special spots; a ride such as a boat or camel is drawn first by `hdRide`, with the pet sitting on it; the countdown week is the home scene plus a packed suitcase, `hdPacked`) plus the shared `Air` (flying), `Airport` and `Business` (flight home). `hdSky` and `hdGround` draw the shared sky and grass, with day and night versions.
- **The character:** `hdBobo` draws the body. Shared helpers draw what every pet has: `hdFace` (eyes, blush, mouth and the moods), `hdExtras` (badge, crown, seat) and `hdSeatBack`. `hdOutfit` draws clothes and `hdProp` held props. A new character only draws its body, so faces, outfits and growth work straight away. `hdBlob` is an optional helper that fills any outline with Bobo's outline and lighting, for rounded or tapered bodies.
- **Food, souvenirs and litter:** `hdAnim` (eating), `hdBadge` (heart badges), `HD_GLY` (menu icons), `hdLitter` (empties on the floor). Souvenirs are tiny pixel maps in `SOUV`.
- **The look book:** `looksSheet()` draws every scene, outfit, food, souvenir and mood on one page. Add `#looks` to the pet's address to see it.

### Time: which scene and when
- **Every clock read goes through `nowMs()`.** That's what makes Preview possible: during a preview, `nowMs()` returns the moment being previewed.
- **Time zones:** `twRaw()` is destination time and `sydRaw()` is home time. The names come from Bobo's Taipei and Sydney, and each pet sets its own zones.
- **Flights are three real moments:** `FLY_AT` (take-off from home), `LAND_AT` (landing) and `HOME_AT` (take-off of the flight home), each a local time with its UTC offset. Overnight flights and date-line crossings just work. The pet shows home time until `LAND_AT` and local time after it.
- **`where(t)`** picks the scene for any moment:
  - home, or `Pre` in the week before take-off;
  - `Air` while flying;
  - the day's city from the plan, or a **special spot** during its time window (like a palace visit);
  - `Airport` on the last day;
  - `Business` from `HOME_AT` until about 2 hours after landing.
- **`outfit()`** matches plan text (viewpoints, markets, bars, shopping) and the forecast (rain, cold, sun) to pick clothes and props.

### The trip plan
At the top of the script, rewritten for each pet:
- `DAYS`: one entry per day: date, city, title, hotel and `[time, place, note]` stops.
- `HOTEL`: where they sleep, usually as an area.
- `SIPS` and `SIPS_LONG`: the daily drinks tips.
- `TODOS`: trip prep before departure.
- `PHR`: about 30 local phrases, for the phrase of the day and the quiz.
- `WISH`: lines for the wish game.
- `ctx()`: the AI prompt for Talk.
- `INTRO`: the three-page intro shown when you tap the pet's name. It never names the travellers.

### Looking after the pet
- **Five food slots** with daily limits: coffee, the signature drink, two dishes and a sweet. Internally they keep Bobo's ids (`coffee boba xlb noodles sweet`) so the logic never changes.
- **Moods** come from what's been eaten, the time of day and pats.
- **Growth:** good days (2 coffees plus the signature drink) make the pet bigger every 2 days, with a crown after 7.
- **Questions** (Yes, No, Later) come up for food, check-ins, bedtime, umbrellas and to-dos. Taps in the first 0.7 s after a question appears are ignored, so a stray tap can't answer it.
- **Messages** are split into pages that fit the 3-line box. Questions and pickers close after 1 minute.

### Saving progress
- **In the browser:** progress lives in the browser's `localStorage` under the pet's own key, `pet4:<PET_ID>`. Every pet gets a unique `PET_ID`, so two pets opened as files never mix, and changing the trip's dates keeps progress. Older save keys (`pet3:`, `pet2:`, `bobo2`) are carried over once.
- **On a pet link with page features** (the app offers pages a database and sign-in): progress also syncs to the viewer's account (`db`), so it follows them across devices.

### Features that read the plan by themselves
These never need editing when a pet is remixed:
- **Talk:** quick answers (next stop, tomorrow, weather) from the plan. Typed questions go to the app's AI on a pet link that has it, then to the plan, then "I'm not sure".
- **Preview:** tap any stop to jump there. Next and Prev step through the trip, Now returns. It's look only: nothing is saved, and it always comes back to now.
- **Weather:** `wxFetch()` gets forecasts from Open-Meteo, or reads a shared forecast on pet links with page features.
- **Touch:** taps on icons, foods, the message box and the scenery.
- **Stamps, bells, souvenirs, the countdown and the two clocks.**

### Games
Five games share one engine:
- **Catch:** the falling item is the local snack.
- **Wish lantern:** fits anywhere; renamed for a local festival if one fits.
- **Phrase quiz:** uses `PHR`.
- **Metro snake:** 18 real stations of the local transit in `MRT_ST`, with line colours in `MRT_LINES`.
- **Stacking game:** a local stackable food.

A remix only changes their names, items and colours.

---

## 2. The skill

```
pixel-travel-pet/
  SKILL.md               the build, step by step (read first)
  references/            loaded at the step that needs them
    code-map.md          where everything lives in index.html
    character.md         designing the character and the sketches
    style.md             the pixel style: palette, outline, light, animation
    backgrounds.md       scenes
    foods.md             the five food slots and everywhere they appear
    welcome.md           the welcome guide sent at hand-over
    extras.md            sharing, weather, home screen icon
    versions.md          saved versions and roll-back
    weather.md           forecasts on pet links with page features (scheduled task)
  scripts/
    render.py            previews, checks and one-call step commands
    apply.py             safe, all-or-nothing edits
  assets/
    base/                Bobo: the pet every remix starts from
    reference/           Bobo's art for side-by-side style checks
    fonts/               Silkscreen, so checks measure text in the real font
```

### The build
1. **Readiness** (`render.py setup`): checks Python, Pillow, Node and the hidden browser (or no-browser mode), decides how weather will work, and copies Bobo into a work folder.
2. **Three questions:** dates and cities, home city, who's travelling.
3. **✋ Trip plan** (`render.py tripdata`): proposes a route if there isn't one. The AI researches the trip and writes it as one JSON plan, and the tool writes it into the pet in one go: days, hotels, flights, time zones, clock labels, weather places, special spots and their time windows, and outfit place words. The plan file stays the single source for later trip changes. `tripdata --export` rebuilds it from a pet when it's lost. The day-by-day plan is shown for approval before any drawing.
4. **✋ Three character sketches** (`render.py sketches`): each idea is shown happy, eating, in the rain, asleep, smallest and biggest with the crown.
5. **The art** (`render.py review … scenes|foods`): each part's edits are applied, checked and rendered beside Bobo's reference art in one call. The AI writes a self-review table for scenes and foods.
6. **✋ The look book,** then any changes.
7. **Finishing** (`render.py final`): phrases, games, name and intro, then icons, the games picture, the walk-through of every Preview moment, and the full check.
8. **Hand-over:** the pet, a welcome guide and the extras.

### `apply.py`: safe edits
The pet is long, and much of it sits on long single lines, so the AI never rewrites the file. Instead it writes a file of edit blocks:
- `@@@ old` / `@@@ new`: replace a text that must match exactly once;
- `@@@ all old`: rename everywhere, whole words only;
- `@@@ function <name>` or `@@@ const <name>`: replace a whole definition;
- `@@@ scene <Name>`: replace or add one scene;
- `@@@ line <start>`: replace one line.

Everything is applied together or not at all, and the script is syntax-checked before anything is saved.

### `render.py`: seeing and checking
It runs the pet in headless Chromium (Playwright) to make pictures and run checks.

**Which browser:** it tries `PET_BROWSER` (a path, a running Chrome's `ws://`/`http://` address, or `none`), then Playwright's own Chromium, then any Chrome or Chromium on the computer. A browser counts only if it actually opens a page, so a broken launcher is skipped.

**No browser (in any app):** `scripts/pixels.cjs` runs the pet's drawing code in Node and records every rectangle, and Pillow paints them at 4x. Sketches, scenes, foods, the look book and icons all work this way. `check` then runs what it can without a browser (script syntax, `PET_ID`, a souvenir per date, the intro, a drawing smoke test), prints `RESULT PARTIAL PASS` and lists what it skipped (games, Preview, text fitting), which the hand-over asks the traveller to try. Setup stops with an error only if there's neither a browser nor Node.

| Command | What it does |
|---|---|
| `preflight`, `setup` | Readiness check; setup also copies the base pet |
| `tripdata` | Writes the JSON plan into the pet (`--edits`, `--tz` and `--home` add the step's edits and a check) |
| `show` | Prints one function, setting or scene, so the AI reads only what it needs |
| `sketches`, `scenes`, `foods`, `looks`, `games`, `walk`, `icons` | Pictures, with `-vs-bobo.png` side by side with the original where it helps |
| `review` | Edits, filtered check and pictures for one part, in one call |
| `final` | Icons, games, walk-through, review-table check and the full check |
| `check` | The full automatic test (below) |

**What `check` tests:**
- **Flights:** it simulates moments before, during and after each flight and fails if the wrong scene shows.
- **Preview:** every plan moment shows the right scene, Now returns, and nothing is saved.
- **Scenes:** every look-book scene can actually appear at some moment (night tiles included).
- **Text:** every message is measured in the real font at phone width and must fit its pages.
- **Interaction:** feeding, Talk, taps, the timeouts and the question guard all work.
- **Contents:** every day has a souvenir, the intro exists and isn't Bobo's, and the pet has its own `PET_ID`.
- **Leftovers:** with `--old`, it lists visible Taipei, boba or Bobo text left behind.

Every FAIL says what to fix. `check --step 2` summarises the drawing still to do while the art isn't done yet.

### Design rules
- **Change content, never ids.** Food ids, game types, outfit names and special scene names stay the same in every pet, so the logic is shared and tested once.
- **A check before words.** A mistake a script can catch becomes a check, not more instructions.
- **Each pet's art is its own.** There are no character templates: the skill gives drawing tools and a style, and each pet's shapes come from its own trip.

---

## 3. Testing the skill itself
Changes to the skill are tested by simulated builds. A fresh AI gets only the skill and "Make my own travel pet", and a scripted traveller answers one question at a time. After hand-over the builder writes a debrief: actions per step, what it read, what was unclear. That's where most improvements in the [change log](../CHANGELOG.md) came from.
