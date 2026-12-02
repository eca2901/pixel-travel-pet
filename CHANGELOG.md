# Change log

All notable changes to Pixel Travel Pet. Versions follow [semantic versioning](https://semver.org):
- **major:** a pet made with the old version needs rebuilding, or the build steps change in a big way;
- **minor:** new features or new checks;
- **patch:** fixes.

Each release on GitHub has a matching tag (`v1.0.0`) and a `pixel-travel-pet.zip` to download.

## [Unreleased]
Planned, see the issues for details:
- Character ideas are always local foods or drinks.
- `tripdata` removes leftover boat code and unused outfit words.
- "Upgrade my pet": bring an older pet up to the newest release, keeping its progress.

## [1.2.0] · 2026-12-02 · Steadier pets, ready to upgrade
Fixes for what new users and the friends they share pets with see first, plus the groundwork for upgrading older pets.
### Added
- **Passport:** the Stamps screen is now a passport. It opens on a cover, then one page per trip day, with up to 4 stamps a day (Here!, the plan's stamp buttons and "Did we make it?" all stop at 4). Each stamp is a sticker-stamp: tinted face, ink frame, a full-colour picture (the day's souvenir, then its foods, then other souvenirs) and a short place name on a ribbon. Tap the cover to open it, the right page to go forward, the left page to go back. `check` tests the cap, the taps and the names.
- **Version stamp:** every pet carries `SKILL_VERSION`, so a pet can be matched to a release later. `check` fails if it is missing.
- **Save-format rule:** progress saves only ever gain fields (each with a default), never rename or lose one. `check` loads an older, smaller save and fails if it breaks the pet.
- **Weather credit:** the forecast in the plan shows "Weather: Open-Meteo.com" (or "MET Norway"), as the data licence asks.
- **Rides check:** `check` renders every special spot at the biggest growth stage and fails if a ride covers the pet.
- **Quiz check:** `check` runs 60 random quiz questions at phone width, so a long question that doesn't fit is caught in every build.
### Changed
- **New name:** the skill is now Pixel Travel Pet (`pixel-travel-pet/`, `pixel-travel-pet.zip`). Say "Make my own travel pet"; pets made earlier, which say "Make my own Bobo", still start it. The browser setting `BOBO_BROWSER` is now `PET_BROWSER`. Bobo is still the base pet every remix starts from.
- **Countdown week:** no separate countdown scene. The week before take-off shows the home scene with a packed suitcase beside the pet (the countdown lines and the flight scene stay). The look book's Countdown tile and Preview follow.
- **Rides drawn first:** a boat or camel is drawn before the pet and the pet sits on it, so its face stays visible at any size. Fixes the camel hiding the pet in one live pet.
- **Sharing:** with page features, the builder asks who will open the pet before sending the link; a link made public later shows a sign-in box, and the skill says how to fix it.
### Published pets
All seven demo pets (Bobo, Shareable, Gela, Nata, Tako, Nana, Lassi) were updated.

## [1.1.0] · 2026-12-01 · Works in more AI apps
From a real build in another AI app (ChatGPT's Codex) and its feedback. Every instruction is now app-neutral.
### Added
- **Drawing without a browser:** sketches, scenes, foods, the look book and icons are drawn with Node.js and Pillow when no browser runs. `check` then runs the tests it can (script syntax, trip data, souvenirs, intro, drawing) and lists the rest to try on a phone.
- **Itinerary approval:** the day-by-day plan is shown for approval or changes before anything is drawn.
- **Trip planning made clear:** the skill says it can plan the route and days from rough dates.
- **Bigger approval pictures** (about 4x), and a quality bar for sketch detail.
### Fixed
- **Setup failed silently:** a failed readiness check now stops setup with an error code and copies nothing.
- **Broken browsers:** browsers are chosen by actually opening a page, so a launcher whose program is missing is skipped. `PET_BROWSER` names a browser (path or a running Chrome's `ws://` address), or `none`. Install attempts report what happened.
- **Approvals as HTML:** every approval is now a PNG in the chat.
- **Sign-in screens on other hosts:** the hand-over says to make an app-hosted link open without a login.

## [1.0.1] · 2026-11-29
### Fixed
- **Phrase quiz:** a long question (local script plus pronunciation and two answers) could run past the 3-line box, so the answers were cut off. It's now split into pages: ▸ means more, and you tap the box or wait for the next page. The answer line pages too. Found on a phone in the India test.

## [1.0.0] · 2026-11-29 · First public release
Bobo started as one pixel bubble-tea pet for a Taiwan trip. These are the upgrades that turned it into a skill that can make a pet for any trip.

### The pet
- **Flights as real moments:** take-off, landing and the flight home with their own time zones, so overnight flights and any time difference work. Countdown week, flight scene and a business-class flight home.
- **Talk:** quick answers from the plan (next stop, tomorrow, weather), plus the app's AI on pet links that have it, with the plan as a fallback.
- **Preview:** jump to any moment of the trip from the plan and step through it.
- **Touch:** tap icons, foods and the message box; tap the scenery, suitcase, sun or litter for surprises.
- **Food asks all day:** morning coffee, afternoon snack, evening treat, a hungry ask and a tidy-up offer. A full drink suggests a food you can still eat.
- **Messages that fit:** text is split into pages that fit the box on any phone; questions and pickers close after a minute; a stray tap can't answer a new question.
- **Weather:** forecasts from Open-Meteo for file pets, or a shared forecast for pet links with page features. The Weather button is hidden when weather is off.
- **The pet introduces itself:** tap its name for a 3-page intro that never names the travellers.
- **Own save slot per pet:** pets never mix progress, and changing trip dates keeps it. Older progress is carried over.
- **Sharing:** pet links for "anyone" open without a sign-in box; file pets are shared by sending the file.
- **Fixes:** the Stamps screen no longer moves the buttons or leaves the stamp behind; bubble tea shows a cup; the countdown scene shows; the business-class scene ends after landing; repeated station names fixed.

### The skill
- **Trip plan as one file:** `tripdata` writes days, hotels, flights, time zones, clocks, weather places, special spots and outfit words in one go, and `--export` rebuilds the plan from a pet, so later trip changes are made in one place.
- **One call per step:** `setup`, `tripdata --edits`, `review` and `final`. About 23% fewer actions per build.
- **Safe edits (`apply.py`):** all-or-nothing edits by text, function, const, scene or line, with a syntax check.
- **Shared character parts:** face, moods, outfits, seat and crown are shared, so a new character only draws its body. Optional `hdBlob` shape helper for rounded and tapered bodies.
- **Side-by-side style checks:** sketches, scenes and foods rendered beside Bobo's reference art; written self-reviews required.
- **`check`:** flights, Preview, every scene reachable (night tiles too), text measured in the real font, taps, timeouts, the question guard, souvenirs, intro, save slot, and leftover Taiwan text. `check` takes about 13 s instead of about 50 s.
- **Pictures:** look book, games, a walk-through of every Preview moment, app icons.
- **Instructions:** a readiness step, three questions, two approvals, a welcome guide and an extras offer; file pets and helper agents covered.

### Tested
Simulated builds from scratch for Italy (Gela), Portugal (Nata), Mexico (Tako and Tito) and Korea (Nana, on both Opus 5.5 and Sonnet 5.5), each passing `check` and the browser tests.
