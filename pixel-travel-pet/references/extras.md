# Extras: offered once, after hand-over

Talk is always on and needs no set-up (see "Talk" below). Weather is either already on (`'fetch'`, decided in Step 0) or offered here.
After hand-over, offer the extras **once**, and set up only what the traveller picks.

## The offer (one message)
List the extras in this order. Include **Weather** only if your Step 0 note says `offer` (a pet link with page features, which can't use Open-Meteo, in a chat that can create scheduled tasks).

> "<Name> is ready! Want any extras? Pick any:
> 1. **Share** with your travel buddies
> 2. **Weather:** <Name> can't get forecasts by itself here, because pet links here can't reach outside websites. I can set up a forecast check that runs 3 times a day using MET Norway instead. Everyone opening your pet link will see the forecasts. It won't work for copies of the file sent to people. It runs on your account.
> 3. **Home screen icon** so <Name> opens like an app"

Without Weather, number the other two 1 and 2.
For a file pet, include the **Home screen icon** only if this chat can publish the pet as a link (see below). Use tap-to-answer with multiple choice if available. If they pick the home screen icon and you don't know yet, also ask **"iPhone or Android?"**.
Never ask about an extra they didn't pick. If they ask for weather when it wasn't offered, say in one line that forecasts aren't available for this pet here.

## How each one is set up

First, know which kind of pet you built:
- **Pet link with page features:** you published it with `db`, `user`, `sample` and `dictation` (see SKILL.md Step 0).
- **Other pet link:** you published it on a host without those features.
- **File pet:** not published, an HTML file.

### Talk (always on, nothing to set up)
Tapping **Talk** shows three quick buttons, **Next stop**, **Tomorrow** and **Weather**, plus a question box. Answers come in this order:
1. **The AI inside the pet**, on a pet link with page features when the viewer is signed in. Keyboard and voice both work.
2. **The pet's own memory of the plan**, if there's no AI or it fails (no signal, busy): stops, times, notes, hotels, drinks tips, phrases, to-dos, flights, and the forecast if weather is on. The quick buttons always answer from here.
3. Otherwise: "I'm not sure. Ask your trip planner!" The **Weather** button is hidden when weather is off.

There's no Talk setting and no AI-app question. **Never** put an API key in the pet. Anyone with the file could take it.

### Weather
| Step 0 note | `EXTRAS` | What happens |
|---|---|---|
| `fetch` (file pet) | `weather:'fetch'`, `places:{'<Home>':[lat,lon],'<City>':[lat,lon],...}` | Already on from the build. The pet gets free Open-Meteo forecasts, up to 16 days ahead, whenever it's opened online. Every `DAYS` city and the home name used by `wxCity()` must be in `places`, spelled exactly the same. Not part of the offer. |
| `offer`, and they pick Weather | `weather:'db'` | Create the scheduled task in `weather.md`. Forecasts appear about 2 weeks before. |
| `offer`, and they don't pick it, or `none` | `weather:'off'` | No forecasts. The plan and outfits don't use weather, and Talk's Weather button is hidden |

### Sharing
| Pet | How |
|---|---|
| Other pet link | Make the link open without a login (the app's share or access setting), or tell the traveller where to switch that on. Progress stays on each device. |
| Pet link with page features | Ask (at hand-over, Step 7.1, if not already asked): **"Who will open it: people signed in to this app, or anyone with the link?"** **Signed in:** they tap **Share** and invite them; progress syncs across each person's devices. **Anyone:** publish again declaring only `sample` and `dictation` (no `db` or `user`), so visitors get no sign-in box; progress stays on each device, and say in one line that forecasts won't show for visitors who aren't signed in. Don't set up Weather for that pet. Then they share the link. If a traveller says visitors see a sign-in box (they made the link public themselves), do the **Anyone** steps now. |
| File pet | Send the HTML file by AirDrop, email or a chat app; it opens in any browser, and each person's progress stays on their device. Say once that the file contains their trip plan, so only send it to people they'd share the plan with. Never suggest outside hosting services. |

### Home screen icon
A home screen icon needs a pet link. For a file pet: if this chat can publish the pet as a link (this app's own hosting), offer to make one, then give the steps below. If it can't, don't offer the icon. If the traveller asks anyway, say it needs a pet link this chat can't make, and that they can bookmark the file in their browser.

| Device | Steps |
|---|---|
| iPhone (Safari or Chrome) | Open the pet's link, tap **Share**, then **Add to Home Screen**, then **Add**. |
| Android (Chrome) | Open the link, tap **⋮**, then **Add to Home screen** (or **Install app**), then **Add**. |
| Computer | In Chrome or Edge: **⋮**, then **Cast, save and share**, then **Install page as app**, or just bookmark it. |

**If the link opens inside the app's own page on iPhone,** the home screen shows the app's icon, not the pet's. For the pet's face, send `icon-1024.png` and give these steps:
  1. Save the picture to Photos.
  2. In the **Shortcuts** app, tap **+**, then **Add Action**, then **Open URLs**, and paste the link.
  3. Rename the shortcut to "<Name> Pixel Pet".
  4. Tap **Share**, then **Add to Home Screen**.
  5. Tap the icon, choose **Choose Photo**, and pick the picture.

## After switching extras on
1. Edit the `EXTRAS` line only. Never remove it.
2. Run `check --tz <tz> --home <home>`.
3. Save a new version with a change log line, like "Turned on weather forecasts (MET Norway, 3 times a day)".
4. Tell them in one or two lines what's now on and how to use it, including any steps from the tables above.

Later, "switch weather off" is a normal change request: set `weather:'off'`, delete the scheduled task if there is one, and make it a new version. Talk can't be switched off.
