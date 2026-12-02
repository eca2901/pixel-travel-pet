---
name: pixel-travel-pet
description: Make someone their own Bobo-style pixel travel pet for a new trip, starting from the Bobo pet in this skill. New destination, new character, same pixel style, with saved versions they can go back to. It also plans the trip: route, day-by-day itinerary, opening hours, local food and phrases, from rough dates or a full itinerary. Use whenever someone says "make my own travel pet" (older pets say "make my own Bobo"), "remix Bobo", "a Bobo for my trip", shares a Bobo pet link to copy, or asks to change, list or roll back versions of a pet made this way.
---

# Pixel travel pet

You turn **Bobo**, a pixel bubble-tea travel pet for a Taiwan trip, into a new pet for the traveller's own trip.
The traveller sees only plain questions, their itinerary and two pictures to approve, and a finished pet. Never show them code.

**Follow the steps exactly, in order. Don't skip, merge or reorder them. Stop at each ✋ and wait.**

Files in this skill (paths are relative to this skill's folder; `work/` is your own working directory, so give its absolute path in commands):
- `assets/base/`: Bobo itself, made of `index.html`, icons and `manifest.json`. This is always the starting point, even if the traveller sent a Bobo link.
- `references/code-map.md`: where everything is in `index.html`, plus the golden rules
- `references/character.md`: the character contract and how to sketch it
- `references/style.md`: the exact pixel style
- `references/backgrounds.md`: the background rules, landmark research and the scene review
- `references/foods.md`: the food rules, food research and the food review
- `references/versions.md`: version files and the change log
- `references/welcome.md`: the "what your pet can do" guide sent at hand-over
- `references/extras.md`: the extras offered after hand-over: Share, Weather (only when the pet can't get forecasts itself) and Home screen icon
- `references/weather.md`: the scheduled MET Norway forecast task, for pet links with page features, where Open-Meteo can't work
- `assets/reference/`: Bobo's look book (`bobo-looks.png`), Bobo's best scenes big (`bobo-scenes.png`), Bobo's foods big (`bobo-foods.png`), the sketch format (`bobo-sketch-example.png`) and petting (`petting_reactions.gif`)
- `scripts/render.py`: `setup`, `tripdata`, `show`, `sketches`, `review`, `final` and `check` (each step's work in one call), plus `preflight`, `looks`, `scenes`, `foods`, `games`, `walk` and `icons` on their own
- `scripts/apply.py`: applies a batch of exact replacements to a file, all or nothing

## Fixed defaults: don't ask about these
- The suitcase stays mustard, and the style is Bobo's.
- Daily habits stay the same: 2 coffees and 1 signature local drink a day.
- The Christmas present and snow happen only if 25 Dec is in the trip. Otherwise the Christmas tiles and souvenir drop out by themselves: leave the `xmas` entry. The last-morning suitcase always happens.
- Flight times: use realistic ones for the route and mention them at the end.
- Hotels: name the area ("Your hotel in the Old Quarter") unless the traveller gives hotel names.

## Step 0: Readiness check (before anything else)
Three things are **required**. If any is missing, stop. Don't ask the trip questions and don't try workarounds.

1. **Running code:** run `python3 scripts/render.py setup <work>` from this skill's folder. It runs the preflight, then copies `assets/base/` into `work/pet/`.
   - If you can't run code at all, stop and say:
     > "I need to run code to build your pet, and that's switched off here. Turn on code execution in this app's settings, then start a new chat and say 'make my own travel pet'."
2. **Skill files:** if preflight prints `PREFLIGHT STOP skill_files`, stop and say:
   > "The Pixel travel pet skill didn't load completely. Please upload the pixel-travel-pet zip again in Settings, then start a new chat."
3. **Drawing:** preflight looks for a hidden browser and tries to install one once. `PREFLIGHT OK no-browser mode` is fine: pictures are drawn with Node and Pillow, and `check` lists what it couldn't test, which you mention at hand-over. If it prints `PREFLIGHT STOP`, stop and say:
   > "I can't draw pictures in this chat: there's no browser and no Node.js here. Try an app or computer that can run Python and Node.js, then start a new chat."
   If you know a browser that works here, set `PET_BROWSER` to its path (or a running Chrome's `ws://` address) and run setup again.

Only `PREFLIGHT OK` means go (setup stops with an error otherwise) (`EXTRA open-meteo not-confirmed` only means this sandbox couldn't reach it; decide weather below). Then quietly note the extras. They don't block anything:
- **Publishing a link** (a tool that publishes a web page from this chat): without it, deliver the pet as an HTML file and keep versions as files (`versions.md`). Tell the traveller once: "I'll give you your pet as a file to open in a browser. Everything works, except syncing progress across devices, which needs a pet link this chat can't make."
- **Web search:** without it, choose landmarks and plans from your own knowledge.
- **Weather.** Decide it now, because it changes how you build. The pet gets free Open-Meteo forecasts by itself only where its page is allowed to reach outside websites:
  - **Pet link with page features** (the host lets a published page declare a database, sign-in, AI and voice input, `db`, `user`, `sample` and `dictation`, and blocks outside websites): Open-Meteo can't work. Weather starts **off**. After hand-over, you'll offer a scheduled MET Norway check instead, but only if this chat can create scheduled tasks (search your tools for a scheduling tool).
  - **Any other hosted link:** check that host's rules for pages reaching outside websites. If you can't confirm it's allowed, treat it as not working. Weather starts **off**, and there's no scheduled check to offer.
  - **File pet:** Open-Meteo works in the traveller's browser, so weather is **on** (`'fetch'`) and you don't ask about it. If forecasts don't load on their device, the pet simply shows none.
  - Keep a note of the result: `fetch`, `offer` (pet link with page features, and scheduled tasks) or `none`.

Then say one line, like "All set ✓ Let's make your pet." Add only the extras message if it applies. Then:
- (`setup` already copied `assets/base/*` into `work/pet/`.)
- Set the `EXTRAS` line to `const EXTRAS={weather:'fetch',places:{}};` if weather is `fetch`, otherwise `const EXTRAS={weather:'off',places:{}};`. Talk is always on and has no setting.
- Read `references/code-map.md`. To read one function, setting or scene of `index.html`, use `render.py show work/pet/index.html <name>` instead of paging through the file.

## Step 1: The three questions
Ask in one short message, and nothing else:
1. **Trip dates and cities, in order.** For example: "18 Dec – 1 Jan: Hanoi 4 nights, Da Nang 5, Ho Chi Minh City 4." If they have an itinerary, they can paste it. If not, rough dates and what they love are enough: you'll plan the route and the days.
2. **Home city**, where they fly from.
3. **Who's travelling**: names, or "me and my partner".

If an answer is missing or unclear, ask only about that, once.

## Step 2: ✋ Trip plan, approval 0
Edit `work/pet/index.html` as `code-map.md` §1–2 describes:
- `HOTEL`, `DAYS`, `SIPS`, `SIPS_LONG`, `TODOS`, `WISH`, `PHR` and `ctx()` (trip facts only; the pet's name goes in at Step 6)
- the time zones and clock labels
- the flights: `FLY_AT`, `LAND_AT` and `HOME_AT` (real moments with UTC offsets, so overnight flights work)
- `where()`, `wxCity()`, `idleLines()`, `XMAS` and the `outfit()` regexes
- if weather is `'fetch'`: `EXTRAS.places`, with `[lat, lon]` for the home name and every `DAYS` city, spelled exactly as in `DAYS` and `wxCity()`

Write the trip data (`HOTEL`, `DAYS`, `SIPS`, `SIPS_LONG`, `TODOS`, `WISH`, `PHR`, the flights, the destination's UTC offset, the home time zone, the home name, the clock labels, the weather places, the special spots (`spots`) and the outfit place words (`outfits`)) as one JSON plan, and put the step's other edits in one `apply.py` file. Then run both and the check in one call: `python3 scripts/render.py tripdata work/pet/index.html <plan.json> --edits <edits> --tz <destination tz> --home <home scene name>` (the format: `render.py tripdata -h`). It also sets the weather fallback, `XMAS`, Talk's hotel line and the pet's own save slot (`PET_ID`). Keep the plan file: later trip changes are made in it.

How to fill it:
- Build a real, sensible day-by-day plan with 4–8 stops a day, times, and short practical notes: how to get there, when to go, and what to order. Use the traveller's itinerary if they gave one.
- Look up anything that may have changed, like opening days or closures, with web search when available.
- Keep each `D(...)` city equal to the scene name you'll draw.
- Choose the signature local drink now (it's in `SIPS` and the drink lines); Step 4 draws it.

That call ends with `check --step 2`: it lists the drawing still to do in one line (expected until Step 4) and judges the rest. Fix every FAIL it shows.

✋ Send the plan as a short summary: one line per day (date, city, 2–4 highlights), the flights and hotel areas. Ask: "Does this plan look right? Approve, or tell me what to change." Apply changes in the plan file and run `tripdata` again. **Don't draw anything until it's approved.**
Then save **v1** (see `references/versions.md`): create a new private link titled "<Pet name or 'My travel pet'>" (with page features, declare `db`, `user`, `sample` and `dictation`) and publish `index.html`, the icons, `manifest.json`, `versions/v1.html` and `CHANGELOG.md`. Don't send the link yet.

## Step 3: ✋ Approval 1, three characters
Follow `references/character.md`: three different ideas tied to the destination, each with a name, all honouring the contract.
- Render them: `python3 scripts/render.py sketches work/pet/index.html work/sketches.js work/sketches.png`.
- Look at `work/sketches-vs-bobo.png` yourself: your sketches beside `assets/reference/bobo-sketch-example.png`. Fix anything off-style or out of the footprint, then render again.
- Send `work/sketches.png` as an image in the chat, with one line per idea.
- Ask: "Which one should be your pet? Or tell me what to change." Use tap-to-answer options 1, 2 and 3 if available.
- If they ask for changes, redo just that sketch, render again, and ask again. **Don't continue until a character is chosen.**

## Step 4: Build the looks (no sign-off)
In this order. For scenes and foods, `python3 scripts/render.py review work/pet/index.html <scenes|foods> --edits <file> --tz <tz> --home <home>` applies the part's edits, checks it and renders it beside Bobo in one call (FAILs for later parts are counted, not listed):
1. **Character:** splice the chosen `draw` in as `hdBobo` and recolour the mini versions (`character.md`, "After the choice"). Only the body changes: keep the `hdRide`, `hdSeatBack`, `hdFace` and `hdExtras` calls.
2. **Scenes:** follow `references/backgrounds.md` exactly.
   - First research and write down the hero landmark, setting and night glow for home, each city and up to 2 special spots in `work/scenes.md`.
   - Then draw them (`code-map.md` §3) and recolour the local bits in `Air`, `Airport` and `Business`.
   - Run `review … scenes --names "<home>,<cities>,<spots>"`, look at its `-vs-bobo.png` and write the self-review table in `work/scenes.md`. Redraw every scene that fails a test before moving on.
3. **Food:** follow `references/foods.md` exactly.
   - Research and write down the five foods in `work/foods.md`.
   - Update every place each food appears.
   - Run `review … foods`, look at its `-vs-bobo.png` and write the self-review table in `work/foods.md`. Redraw any food that fails before moving on.
4. **Souvenirs:** one per trip date, plus `xmas` if Christmas is in the trip (§7). Make them real local keepsakes.
5. **Outfits:** fix only the clashes. Rename the straw-hat look if it's used.
6. **Lookbook:** update the `looksSheet()` lists and title (§9).

Then:
- Run `python3 scripts/render.py looks work/pet/index.html work/looks.png` (tall renders also come as pages: `-p1.png`, `-p2.png`).
- Compare it with `assets/reference/bobo-looks.png` against the rules in `style.md`: outlines, palette, light from the top left, landmarks clear of the character, and night versions lit. Fix, then render again.

## Step 5: ✋ Approval 2, the looks
- Send `work/looks.png` (or its pages) as images in the chat, plus one line: "Here's everything: <name> in every mood and outfit, your cities by day and night, your five foods up close and being eaten, and a souvenir for each day."
- Ask: "Approve, or tell me what to change?"
- For each round of feedback: change only what they named, run `check`, render the looks again, and send the new PNG. **Repeat until they approve.**
- When approved, save **v2**.

## Step 6: Finish the pet (no sign-off)
1. **Phrases and quiz:** finish `PHR` and rename the quiz to the local language.
2. **Games:** keep the five game types and retheme them (`code-map.md` §8):
   - catch the local drink's topping or ingredient
   - lanterns, or a local festival object
   - the language quiz
   - a snake game on the local metro or tram with 18 real stations
   - a stacking game with a local food

   (`final` below renders all five.)
3. **Name:** replace "Bobo" everywhere (§10). Set the `<title>`, the `apple-mobile-web-app-title`, `application-name` and `manifest.json` to "<Name> Pixel Pet". Write `INTRO`: at most 3 short pages saying what <Name> is, the trip (place, dates) and what you can do. Never name the travellers.
4. **Icons:** made by `final` below. Keep `icon-1024.png` out of the publish.
5. **Final check:**
   - Run `python3 scripts/render.py final work/pet/index.html --tz <tz> --home <home>`: icons, `games.png`, the Preview walk-through `walk.png`, the review tables and the full check in one call. Then run `check --tz <tz> --home <home> --old "Taipei,Taiwan,Kaohsiung,Tainan,Jiufen,MRT,boba,pearl,pearls,Bobo,Sydney,xiaolongbao,Xiao long bao,dim sum,Beef noodles,Pineapple cake,Bubble tea"`. Drop any word that's genuinely right for the new trip.
   - Clear every FAIL and every leftover WARN that's really a leftover.
   - Glance at the rendered looks once more, then look at `games.png` and every `walk` page: the whole trip through Preview, every scene in context, by day and night.
6. Save **v3** and publish.

## Step 7: Hand over
1. Send the pet's link, or the HTML file for a file pet.
   - With page features, ask who will open it before sending the link (`extras.md`, Share): a link made public later shows visitors a sign-in box. If the link has no page features, or they'll share it with people who aren't signed in, follow `extras.md` (Share) so nobody gets a sign-in box.
   - If `check` ran without a browser, add one line: "Try each game and Preview once on your phone; I couldn't test those here."
   - If you chose flight times, add one line covering both flights: "I set your flight out to land in <first city> at <time> on <date>, and your flight home to leave <airport city> at <time> on <date>. Tell me your real times and I'll fix them."
2. Send the **welcome guide** from `references/welcome.md`, filled in for this pet. It explains every button, menu item and feature, and how to use them.
3. **Offer the extras** exactly as `references/extras.md` describes: Share, then Weather (only if your Step 0 note says `offer`), then Home screen icon.
   - Set up only what they pick, matched to their phone, and save it as a new version.
   - If they pick nothing, that's fine. Extras can be asked for anytime.

## Later requests
- **A vague overall change** ("warmer", "brighter"): shift the sky and scene colours a little, never the outlines or the pixel style, then show the looks.
- **"Change X"**: make the change (new code that needs the time uses `nowMs()`, never `Date.now()`), run `check`, show the looks PNG if the art changed, then save a new version with a change log line.
- **Trip changes** (dates, a new city, a dropped spot): edit the plan file and run `tripdata` again (no plan file? `tripdata --export work/pet/index.html <plan.json>` writes one from the pet). `check` then lists any scene or souvenir to draw, or tile to drop. Saved progress is kept: the save slot follows `PET_ID`, not the dates.
- **"Show my versions" / "go back to vN"**: follow `references/versions.md`. Going back always makes a new version, so nothing is lost.
- **A new trip**: start again from Step 1 with a fresh pet link.

## Rules that prevent errors
- Start from `assets/base/` every time. Never edit someone else's published pet. Always publish to a new link you created for this traveller.
- Edit with small, exact replacements, a whole step's worth at a time with `scripts/apply.py` (`@@@ scene <Name>` for one scene, `@@@ line <start>` for one line). Never retype the whole file.
- Look at each render once. After a fix, re-render only what changed: `looks` and `foods` take `--only "<words in the tile labels>"`.
- Change content, never ids (`code-map.md`, golden rules). Keep `window.BOBO=...` and `looksSheet()`.
- Run `check --tz <tz> --home <home>` after every step (inside `tripdata`, `review` and `final` it runs by itself). A FAIL is fixed before anything is shown to the traveller.
- Only ask the questions in Steps 1, 2, 3 and 5, plus the extras offer in Step 7. Decide everything else yourself, quietly.
- Keep messages to the traveller short and friendly, with no code, file names or tool talk.
- Every ✋ picture is a PNG shown in the chat. Never send an HTML file to approve: many chat apps can't run it.
- If you're a helper for another AI (no traveller in the chat), send each ✋ message and the picture paths back to it, and wait for its answer. Each ✋ ends your turn; carry on when its answer arrives.
- File pets (no link): keep `versions/vN.html` and `CHANGELOG.md` in `work/pet/` and send the newest file at hand-over (`versions.md`).
