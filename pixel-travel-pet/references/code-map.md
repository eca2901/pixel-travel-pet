# Bobo code map

The pet is one file, `index.html`. All the script sits inside one `{ ... }` block.
Find things by name with grep. Put a step's edits in one file and apply them together with `scripts/apply.py` (each old text must match exactly once; nothing is written if any edit fails). It can also replace a whole `function` or `const` by name, and rename a word everywhere; run it with no arguments for the formats.
Never rewrite the whole file in one go.

## Golden rules (these stop most bugs)
- **Change content, never ids.** Keep every id, key and type name: food ids `coffee boba xlb noodles sweet clean`,
  food keys `c b x n s`, game types `catch lantern quiz mrt dim`, outfit names, face names,
  the zone codes `'TPE'` / `'SYD'` (they are internal labels, not shown to anyone), and the special scene names
  `Air Airport Business`. Change only what people see: names, text, colours, pixel art.
- Keep the line `window.BOBO={DAYS,HOTEL,SOUV,FOODS,TODOS,PHR,GAMES,EXTRAS,FLIGHT:{FLY_AT,LAND_AT,HOME_AT}};` at the end of the script. The checks need it.
- Keep `looksSheet()` working. It is how everyone sees the art.
- Run `render.py check` after every step.
- **Time comes from `nowMs()`, never `Date.now()`.** During a preview (§11), `nowMs()` is the previewed moment. Any new code that needs the time uses `nowMs()`.
- **Grep `REMIX:` once you've chosen the character and foods.** These comments mark Bobo-only bits that are easy to miss:
  the header label, Bobo's straw on the metro train head, the empty boba cups in `hdLitter`, the red lantern in the stack game's kitchen and the quiz cheer `加油!`. Change each one to fit the new pet. You can leave the comments in.

## 1. Trip data (top of the script)
| Name | What it is | What to do |
|---|---|---|
| `HOTEL` | key → where they sleep | Use the area ("Your hotel in the Old Quarter") unless the traveller gave a hotel name |
| `DAYS` | `D(date, city, title, hotelKey, [[time, place, note], ...])` | One per trip day, home day not included. Times `HH:MM` or `''` for a backup line. City names must match scene names exactly |
| `SIPS`, `SIPS_LONG` | coffee + local drink per date | Rewrite for the new place |
| `TODOS` | `[id, text, due date]` | Trip prep: tickets, eSIM, visas or arrival cards, online check-in |
| `WISH` | wishing-well lines | Rewrite |
| `PHR` | `[local script, pronunciation, English]`, about 30 | Local language. If the place speaks English, use local slang |
| `phraseOfDay` | picks a phrase by date, counting from the first plan day | Leave |
| `ctx()` | prompt for the AI's Talk answers (pet links with page features) | Rewrite who, where, dates, hotel areas, tastes, transport words ("MRT line or exit"). The pet's name goes in at Step 6 |

## 2. Time and the flight
- `twRaw()` is destination time. It uses a fixed `+8` hours offset (Taiwan has no daylight saving).
  For a destination with daylight saving, change it to the same `Intl.DateTimeFormat` pattern `sydRaw` uses, with the destination time zone.
- `sydFmt`, `sydRaw`, `sydF` hold home time (`'Australia/Sydney'`). Change the time zone for the new home.
- `clocks()` shows the labels `'TPE '` and `' · SYD '`. Change these to the airport or city codes, for example `'HAN '` (`tripdata`: `clock_labels`). Leave the `'en-CA'` and `'en-AU'` locales: they only set the number format.
- Keep the `(ms=Date.now())` parameter on both `twRaw` and `sydRaw` when you change them. The flight lines below call them with a moment.
- **The flights are three real moments**, each written as the local time plus that airport's UTC offset on that date (check daylight saving):
  - `FLY_AT`: take-off from home, e.g. `Date.parse('2027-04-09T21:15:00+10:00')` (Melbourne, 9 Apr, 9:15pm)
  - `LAND_AT`: landing at the first city, e.g. `Date.parse('2027-04-10T13:20:00+01:00')` (Lisbon, next day)
  - `HOME_AT`: take-off of the flight home, on the last plan day, e.g. `Date.parse('2027-04-17T15:20:00+01:00')`. It can leave from a different city than the last plan city (a morning train to the airport city). Put that journey in the last day's plan and use the airport's UTC offset
  Overnight flights and any time difference work. `LAND_KEY`, `LAND_MINS` and `FLY_KEY` are worked out from these, so don't edit them.
  The pet shows home time until `LAND_AT` and destination time after it. They drive the countdown week (7 days before take-off: home scene plus `hdPacked`, the packed suitcase), the `Air` scene, the travel-day lines, and `Airport` and `Business` on the last day.
  Pick realistic times for the route if none were given, and mention both flights at the end.
  `check` simulates moments before, during and after each flight and FAILs if the wrong scene shows.
- `where(t)` picks the scene for the current time:
  - `'Air'` while flying out
  - home before and after the trip
  - `'Airport'` on the last day (`LASTDAY`)
  - `'Business'` from the flight home (`HOME_AT`) until about 2 h after it lands (`HOME_DONE`, worked out for you)
  - `'Boat'` and `'Jiufen'` for specific Taiwan dates
  
  Replace the Boat and Jiufen lines with a special spot for the new trip, or delete them. The Boat spot also appears in `hdGround` (its ground), `hdRide` (the boat) and `outfit()` (`wh!=='Boat'`): change or delete those with it. `check` fails if a look-book scene never shows at any Preview moment. The last day and the flight home come from `LASTDAY` and `HOME_AT`, so there's nothing else to update.
- `wxCity()` gives home before landing and the day's city after. Change `'Sydney'` and the `'Taipei'` fallback (`tripdata` sets both, and the home name in `where()`).
- `idleLines()` has Taiwan text: 乾杯, the mangrove line and boba lines. Rewrite them. The countdown and flight lines use `DAYS[0].city` and the landing time by themselves.
- `XMAS`, `isXmas`, `hdSnow`, `hdPresent`, `openPresent` are the Christmas surprise. Keep it only if 25 Dec falls in the trip; otherwise set `XMAS` to a date outside the trip. The Santa hat on Christmas Eve and Day follows `XMAS` by itself, and the look book drops the Christmas tiles when `XMAS` is outside the trip.
- `LASTDAY` is the last plan date, which is when the suitcase replaces the basket.

## 3. Scenes (backgrounds)
- `hdSky(Q,h,dark,fr)` and `hdGround(Q,night,kind)`: shared sky and grass. Leave these.
- `hdScene(Q,name,night,fp)` has one `if (name === "...")` block per scene. Existing blocks:
  - `Taipei`, `Jiufen`, `Kaohsiung`, `Tainan`, `Boat`: replace with the new cities and special spots
  - `Sydney`: rename and redraw for the new home
  - `Air`, `Airport`, `Business`: keep, but recolour anything local (signs, the plane's tail)
- The old low-res `scene()`, `sky()`, `ground()` and `bobo()` were removed (28 Nov). Edit one scene at a time with `@@@ scene <Name>` in `apply.py`; a new name is added to `hdScene`.
- **Special spots** (Bobo's Boat and Jiufen): a scene for part of one day, set by `spots` in the trip plan (date, from, to, its idle line and an optional side or head item). Draw its own ground if it needs one. Its "at night" look-book tile only if the time window reaches 19:00 (`check` fails otherwise). With no boat trip, delete the Boat code in `hdGround`, in `outfit()` and the boat in `hdRide`.
- A scene draws behind the character. The ground line is y=76 and the character stands at x≈48, base 82. Keep landmarks to the right (x 60–127) and the far left, so the character stays clear.
- A ride (boat, camel) is drawn first, in `hdRide`, which returns how far to lift the pet onto it. The pet's face must stay visible at the biggest stage (`check` tests it).

## 4. Character
See `character.md`. The functions are:
- `hdBobo` for the body
- `hdOutfit` for clothes
- `hdProp` for held props
- `petFx` for petting motion. It uses `o.strawDx` and `o.giggle`; map these to the new character or ignore them.

Mini versions of the character appear in:
- `drawMrt`: the train head uses `#d9a46a` and `#f0c890`, plus Bobo's red straw on top (`Q(x+5,y-3,2,3,'#e5304a')`, marked `REMIX:`). Recolour the head to the new body colours and replace or remove the straw.
- `SOUV` on the second-last day: "Boba keyring, a tiny Bobo twin". Make it a tiny version of the new character.
- the Dim sum stack game, which calls `hdBobo` itself and needs no change.

## 5. Outfits picked by the plan
`outfit(t,night)` matches plan text with regexes such as `elephant|taipei 101`, the night market names and `hanko|alchemy...`. Rewrite these for the new plan's place names:
- viewpoints → camera
- food tour → chef
- night markets or street food → lantern
- bars → cocktail
- shopping → bag
- `'Tainan'` straw hat → a hot or sunny city, or delete
- Christmas → santa or antlers

The weather outfits (umbrella, jacket, beanie, shades) are automatic. Leave them.

## 6. Food
Everything is in `foods.md`: the five slots, every place a food appears (`FOODS`, `hdAnim`, `DRINK_VIA_STRAW`, `hdProp`, `HD_GLY`, `hdBadge`, the snack emoji and food lines), the drawing rules and the review.
Keep the ids `coffee boba xlb noodles sweet clean`, the keys `c b x n s` and the `max` values.

## 7. Souvenirs
`SOUV['YYYY-MM-DD'] = [name, note, pixel rows, colour map]`. You need one entry for every `DAYS` date, plus `'xmas'` (a Christmas present) if Christmas is in the trip.
- Pixel rows are 8 or fewer wide, 5 to 8 tall, `.` for empty.
- Colours come from the style palette.
- They appear in the basket (`hdBasket`), the plan drawer and the suitcase (`hdSuitcase`).
- They are also the passport stamps (`drawPassport`), with the feed-menu foods (`PP_PROP`, in `FOODS` order) and plan-stop names (`ppShort`). Nothing to redraw: look at the passport tiles in the look book.

## 8. Games (you do these, no sign-off)
- `GAMES` holds the menu names. Keep the order and change the names, for example `'Catch pearls'` → `'Catch coffee beans'`.
- **Catch:** `hdPearl` draws the falling item, and `endGame()` text says "pearls".
- **Sky lantern:** it fits anywhere. Rename it if a local festival fits better, such as paper boats or kites.
- **Quiz:** it uses `PHR` and is named `'Mandarin quiz'`. Rename to the local language, and change the win cheer `加油! Great!` to a local one.
- **MRT snake:**
  - `MRT_LINES` holds the line colours
  - `MRT_ST` holds 18 real stations `[name, local name, line]` on the local metro, tram or bus. The local name shows only when it differs (accents ignored), so where names use Latin letters, give `''`. The line keys (`R`, `BL`, `G`, `BR`) are internal: recolour `MRT_LINES`, keep the keys
  - `MRT_FOLK` holds the passenger types
  - `mrtToday()` has a `'raohe'` special case to remove
  - the texts say "MRT"
- **Dim sum stack:** `DPIECES` holds the shapes (keep them). Look in `drawDim` and `dsBasket` for the steamer and dumpling art, the Chinese red lantern on the kitchen wall (marked `REMIX:`) and the "rows served" text. Restyle it to a local stackable food, such as banh mi, sushi or macarons, and swap the lantern for a local decoration.
- `exitGame()` and `finishArcade()` hold the messages.

## 9. Lookbook
`looksSheet()` hard-codes these lists:
- **Backgrounds:** labels and scene names. Update them to the new home, cities and special spots.
- **Outfits:** the 'Tainan straw hat' label.
- **Surprises:** the scene names `'Kaohsiung'`, `'Tainan'` and `'Taipei'`.
- **Moods:** the scene `'Taipei'`.
- **Title:** 'Bobo look book'. Use the new pet name.

## 10. Names and icons
- The pet name "Bobo" appears in texts, `ctx()`, the `<title>`, `apple-mobile-web-app-title`, `application-name`, `aria-label`s and `manifest.json`. Search for `Bobo` and replace it everywhere, except the `bobo2` storage key and function names.
- The header label at the top of the screen, `Bobo · 台灣`, becomes `<Name> · <Country>` in English, e.g. `Nata · Portugal`.
- The icons are `apple-touch-icon.png`, `icon-192.png` and `icon-512.png`. Make them with `render.py icons`.

## 11. Extras, saved data and weather
- `EXTRAS` (just under the trip data comment) holds only weather (`off`, `db`, `fetch`) and `places` (coordinates for `fetch`). See `extras.md`. Edit only this line for extras.
- **Talk is always on.** `startAsk()`, `typeBox()`, `ask()` and the Talk memory (`memNext`, `memTomorrow`, `memWeather`, `memAnswer`) read the trip data by themselves. Leave them alone. Only `ctx()` (§1) and the question box's placeholder text change.
- `wxFetch()` gets Open-Meteo forecasts. Leave it alone.
- **Messages** (`pages`, `show`, `say`, `uiAt`): text is split into pages that fit the 3-line box (5 at most), and questions, the food picker and Talk answers close after 1 minute. Leave them alone. `check` measures every message in the real font.
- **Touch** (`tapScene`, `fx`, the icon and message-box taps): taps work alongside the buttons, and tapping the litter, suitcase, basket, sun or any scenery gives a small surprise (on scenery, the pet looks and says "Ooh!"). It works on any scenery by itself. Leave it alone.
- **Preview** (`PV`, `nowMs`, `pvList`, `startPreview`, `stopPreview`, `#drP`, `#pvNow`): in the plan, tapping any stop, or Countdown, Flight out, Flight home or Home again, makes the pet show that moment so every scene can be seen. Next and Prev step through the plan, and Now returns.
  - It is look only: no saving, questions, souvenirs or bells.
  - It always returns to now: the Now button, 3 minutes without a press, leaving the page, or reloading.
  - It reads the trip data and the flight moments, so leave it alone. `check` tests it.
- Progress is stored per user in db `data/users/<id>`, plus `localStorage` key `SAVE_KEY` (per pet). Leave it. A new pet link starts fresh. Save format: only add fields, each with a default in `st`; never rename or remove one (`check` loads an older save). `SKILL_VERSION` stamps the release; leave it.
- Weather is read from db doc `weather/latest`. See `weather.md`.
- Capabilities the page uses are `db`, `user`, `sample` (Talk) and `dictation`. Declare all four on a new pet link with page features (a pet for anyone with the link: only `sample` and `dictation`, see `extras.md`).
