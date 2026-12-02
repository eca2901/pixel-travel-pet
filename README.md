# Pixel Travel Pet: your own digital pixel travel buddy 🧋✈️

**Version 1.2.0** · [Change log](CHANGELOG.md) · [How it works](docs/HOW-IT-WORKS.md) · [Pet gallery](PETS.md) · Free for personal use ([CC BY-NC 4.0](LICENSE))

**Turn your next trip into a tiny pixel pet that lives it with you.**

Tell your AI app where you're going. About 15 minutes later you have a little virtual pet made for *your* trip, with:
- its own character, drawn from the food or culture of where you're going
- pixel scenes of your actual cities, by day and by night
- your itinerary, local foods, phrases, souvenirs and games

It counts down to take-off, flies with you, wakes up in each city on the right day, changes outfits with the weather, and asks if you made it to the museum.

It's a [skill](https://agentskills.io), an open format that AI apps which can run code read. Say **"Make my own travel pet"** and it does the rest. See [Tested on](#-tested-on) for the apps and models we've tried.

**No itinerary yet? It plans the trip too.** Give it rough dates and what you love, and it proposes a route, researches each day's stops, opening hours, local food and phrases, and builds the day-by-day plan for you to approve.

![Busan by day and by night, with Nana the banana milk pet](docs/images/scenes.png)

---

## 🎮 Try a demo pet

Real pets made with this skill. They open in any browser, and no account is needed.

| Pet | Trip | Open it |
|---|---|---|
| **Bobo** 🧋 the bubble tea cup, the original | Taiwan, 20–29 Dec | [Play Bobo](https://claude.ai/artifact/6k6qPtZ8FdXaqV7QfewSaV) |
| **Gela** 🍨 a pistachio gelato cup | Italy: Rome and Florence, 3–9 June | [Play Gela](https://claude.ai/artifact/Kko6b7LAZPuDBPok7fMktg) |
| **Nata** 🥧 a little pastel de nata | Portugal: Lisbon and Porto, 10–17 April | [Play Nata](https://claude.ai/artifact/5RwyofeMVycgJQ8st1UGfv) |
| **Nana** 🍌 a banana milk carton | South Korea: Seoul and Busan, 5–13 May | [Play Nana](https://claude.ai/artifact/4z2eLT1wTzdNenMDHMWbct) |
| **Tako** 🌮 a little taco | Mexico: Mexico City, 12–18 March | [Play Tako](https://claude.ai/artifact/GEWUD3Rbj51h81KcSQpfKo) |
| **Lassi** 🥛 a glass of lassi | India: Mumbai and beyond | [Play Lassi](https://claude.ai/artifact/G4aHrTeKsXenovR2WzL6nk) |

More pets, including ones made by other people, are in the **[pet gallery](PETS.md)**.

---

## ✨ What your pet can do

### It lives your trip
- **Your cities in pixel art,** with a scene for home and for every city, by day and by night. There are special scenes for big moments, like a palace visit or a hillside village.
- **Countdown week** (the home scene with a packed suitcase beside the pet), then a **flight scene** on travel day. On the way home there's a business-class seat.
- **The right place at the right time:**
  - It follows your itinerary and your time zones, overnight flights included.
  - Two clocks show home time and local time.
  - A bell rings 15 minutes before your next stop.
- **Outfits that change by themselves:**
  - an umbrella when rain is forecast, a beanie when it's cold, sunglasses in the sun
  - a camera at viewpoints, a chef's hat at food markets, a shopping bag for shopping
  - whatever fits your trip, like a hanbok on palace day in Korea
- **A souvenir every morning** of the trip goes into its basket. On the last morning, the basket becomes a packed suitcase.

![Nana's look book: scenes, outfits and eating](docs/images/look-book.png)

### You look after it
- **Feed it the local food and drink:** your trip's signature drink plus four local dishes, each with a daily limit. Empty cups pile up until you tidy.
- **Moods and growth:** it gets hungry, sleepy, sad or happy. Good days make it grow, and after a week it earns a crown 👑.
- **Petting:** pat its head, tickle its tummy, tap fast for a twirl. Too many pats and it goes shy.
- **It talks to you:** a coffee in the morning? A snack? Did we make it to the market? Answer **Yes**, **No** or **Later**.
- **Tap surprises:** tap the scenery, the suitcase, the sun or the plane.

![Petting reactions](docs/images/petting.gif)

### It's your trip companion
- **📅 Plan:** each day's stops with times, tips, the weather forecast and the day's souvenir. Before the trip it's your to-do list.
- **🏅 Stamps:** tap **Here!** at each stop to stamp your passport: one page a day, up to 4 stamps, each with the day's souvenir or food and a short place name. Tap the pages to turn them.
- **💬 Talk:** quick answers for **Next stop**, **Tomorrow** and **Weather**, or type a question (where's our hotel, how do I say thank you). If your app publishes pet links that can use its AI, the pet's AI answers anything about your trip.
- **⏩ Preview:** jump to any moment of the trip plan and see what the pet will look like in the future.
- **🗣️ A phrase of the day,** plus a quiz to practise.
- **🌦️ Forecasts:** from Open-Meteo, up to 16 days ahead.

> **Tip:** before its trip, a pet shows the countdown. To see a city, open **📅 Plan**, tap any stop and the pet jumps to that moment. **Next** walks you through the whole trip. Press **Now** to come back.

### Five mini-games, rethemed for every trip
Catch-the-snack, a wish lantern, a phrase quiz, a metro snake on your city's real stations, and a stacking game with the local food. Each one is 2 minutes and keeps your best score.

![The five games, rethemed for Korea](docs/images/games.png)

### Built to share
- **One file** that works offline and opens in any browser, on any phone or computer. Each person keeps their own progress.
- **Or a web link** if your app can publish web pages. It can go on your home screen, and where the app offers a database and sign-in, progress syncs across devices.
- **The intro never names the travellers,** so it's safe to show friends.
- **Change anything, anytime:** "change day 3", "make Nana blue", "go back to the last version". Every change is saved as a new version. If your trip dates change, progress is kept.

---

## 🧑‍🎨 How it's made

1. **Three questions:** your dates and cities, your home city, and who's travelling.
2. **✋ Your trip plan:** it proposes a route if you don't have one, researches your stops, local foods, phrases and opening hours, and picks sensible flight times. You approve the day-by-day plan or ask for changes.
3. **✋ Pick your pet:** three character ideas from your destination, each shown happy, eating, in the rain, asleep, small and grown.
   ![Three character ideas for a Korea trip](docs/images/character-sketches.png)
4. **The art:** your character, every scene by day and night, foods, souvenirs and outfits, each checked side by side against the original Bobo so the style stays consistent.
5. **✋ Approve the look book,** or ask for changes ("more beach in Busan, please").
6. **Finishing:** phrases, quiz, the five games rethemed, name and intro, app icons, and a full automatic check (flights, scenes, text that fits, every game).
7. **Hand-over:** your pet, plus a welcome guide to everything it does and a few optional extras (share it, weather, home screen icon).

You answer three questions and approve three times: the plan, the character and the look book. The AI does the rest.

---

## 🚀 Get started

1. Download **`pixel-travel-pet.zip`** from the [latest release](../../releases), or zip the `pixel-travel-pet` folder yourself.
2. Add it to your AI app as a skill. It needs an app that can **run code** (Python) and read skills; in a chat app that's usually a skills or code setting, and in a command-line agent its skills folder. Your app's help explains where.
3. Start a new chat and say: **"Make my own travel pet"**.

**What you get depends on your app, not on the skill:**
- **App can publish web pages:** you get a **pet link** you can put on your home screen. If the app lets pages use its AI, sign-in and storage, you also get Talk's AI, voice input and progress synced across devices.
- **App can't publish:** you get a single HTML file. Everything works except Talk's AI and syncing, and it opens in any browser.
- **No browser in your app?** The skill finds one if it can, and otherwise draws its pictures with Node.js and Pillow, then tells you which checks to try yourself on your phone (games, Preview).
- **Sharing a link:** the skill makes it open without a login, so friends don't hit a sign-in screen.

### 🧪 Tested on
| App | Model | Est. tokens | Time | Est. cost |
|---|---|---|---|---|
| Claude | Claude Opus 5.5 | \~11M in (nearly all cached), \~70k out | \~17 min | \~$5 |
| Claude | Claude Sonnet 5.5 | \~7.5M in (cached), \~50k out | \~12 min | \~$2 |
| ChatGPT | GPT-6.2 Sol | \~1.08M in, \~22k out (its own estimate) | \~7 min | \~$0.48 at API rates (about 12 ChatGPT Work credits) |

Claude figures are from a 7-day, two-city Korea trip with prompt caching. ChatGPT figures come from other trips, so compare them roughly. Tried it somewhere else? Tell us in a bug report or share your pet, and say which app and model.

---

## 📋 Requirements

| Item | Needed | Notes |
|---|---|---|
| An AI app that runs code and reads skills | Yes | Chat apps often run code in their own sandbox, with the rest built in |
| Python 3 | Yes | |
| Pillow (Python imaging) | Yes | Installed by the skill if it can (`pip install pillow`) |
| Node.js | Yes | Trip changes, and drawing without a browser |
| A hidden browser (Playwright + Chromium) | Optional | Installed on first run where allowed; it draws and tests the pet. Without one, pictures are drawn with Node.js and Pillow and the interactive tests are listed for you to try. To use a browser you have, set `PET_BROWSER` to its path or a running Chrome's `ws://` address |
| Internet | Yes | Research, fonts, forecasts |

You don't need to open a browser yourself. The skill runs everything in the background and checks that it's ready before it starts. If something essential is missing, setup stops with an error and says what to install.

---

## 🤖 Which model?

The pixel art depends a lot on the model. These are the ones we've measured:

| Model | Result | Builder time\* |
|---|---|---|
| **Claude Opus 5.5** (recommended) | Best characters, richer extras (e.g. a hanbok outfit for palace day) | \~17 min |
| Claude Sonnet 5.5 | Works fully and passes every check. Scenes are nearly as good; characters are simpler | \~12 min |
| GPT-6.2 Sol (ChatGPT) | Works fully and passes every check. Scenes are nearly as good; characters are simpler. Comparable to Claude Sonnet 5.5 | \~7 min |
| Claude Haiku | Not recommended for the pixel art | n/a |

\*Claude times were measured on the same Korea trip script. The ChatGPT time is from its South Africa trip. None include the time you take to answer.

---

## 💸 Cost and token usage

Measured with Claude models on test builds of a 7-day, two-city trip (Seoul and Busan), from "Make my own travel pet" to hand-over:

| Measure | Opus 5.5 | Sonnet 5.5 |
|---|---|---|
| Actions (tool calls) | 73 | 51 |
| Conversation size by the end | ~254k tokens | ~234k tokens |
| Input tokens, total (est.) | ~11M, almost all re-read from the cache | ~7.5M |
| Output tokens (est.) | ~70k | ~50k |
| **Cost with prompt caching (est.)** | **~$5** | **~$2** |
| Cost without caching (est.) | ~$49 | ~$15 |

- **On a subscription plan** there's usually no per-token bill: a build counts towards your plan's usage limits. It's a big task, so leave room for it.
- **On an API,** you pay per token. The estimates above use these prices per million tokens: Opus 5.5 $4 input, $20 output, $0.20 cache hits; Sonnet 5.5 $2, $10, $0.10 ([pricing](https://platform.claude.com/docs/en/about-claude/pricing)). Other models cost differently.
- **Why caching matters:** every action re-reads the whole conversation so far, and the pictures the builder looks at make that big. Cached re-reads cost about a twentieth of the normal input price.
- Estimates come from the measured conversation size and action count. Bigger trips, more changes or more cities cost more.

### Keep caching working (and costs down)
- **Answer in one sitting.** The cache lasts 5 minutes and is refreshed each time it's used. A longer pause, at a question or an approval, means the conversation is written to the cache again (about $1.30 near the end of an Opus build).
- **Most apps** cache automatically, so there's nothing to set.
- **On an API,** turn on your provider's prompt caching, and a longer cache option if your answers are often slow.
- **Ask for changes in one message** ("more beach and a bigger hat") rather than one at a time.

---

## 🔒 Privacy
- **Pets you share contain your trip plan** (stops, hotel areas, flight times), so share them only with people you'd share the plan with.
- **The intro never names the travellers.**
- **Forecasts** come from Open-Meteo with your cities' coordinates. Nothing else leaves the pet, apart from your app's AI when you use Talk on a pet link that has it.

---

## 🐾 Share your pet
Made a pet you're proud of? Add it to the **[pet gallery](PETS.md)**: open a "Share your pet" issue or send a pull request. Check it doesn't show private details first, since a pet holds your trip plan.

---

## 📁 What's in this repo
```
README.md              this page
CHANGELOG.md           what changed in each version
PETS.md                the pet gallery: add yours
LICENSE                free for personal use, credit required, no commercial use
docs/HOW-IT-WORKS.md   the technical tour: the pet, the build, the checks
pixel-travel-pet/      the skill: add this folder (or its zip) to your AI app
  SKILL.md             the step-by-step instructions the AI follows
  references/          guides for the character, scenes, foods, games and hand-over
  scripts/render.py    draws previews and checks the pet (flights, scenes, text, games)
  scripts/apply.py     safe, all-or-nothing edits to the pet
  assets/base/         Bobo, the original pet every remix starts from
docs/images/           pictures for this README
```

---

## 🏷️ Versions
- The current version is in `VERSION` and at the top of this page.
- Every release has a tag (`v1.0.0`), a `pixel-travel-pet.zip` to download, and an entry in the [change log](CHANGELOG.md).
- When you report a bug, say which version you used.

---

## 🙏 Credits and licence
**Free for you, not for sale.** Pixel Travel Pet is licensed under [CC BY-NC 4.0](LICENSE):
- **You can:** make pets for yourself, your family and your friends; copy, share and adapt the skill.
- **Please credit:** keep the licence and add "Based on Pixel Travel Pet by [Your name]" with a link to this repository. For a public pet, "Made with Pixel Travel Pet" and a link where you share it is enough.
- **You can't:** sell pets or the skill, make pets for paying customers, or use it for a business, without asking first.

Also:
- The pixel font is [Silkscreen](https://fonts.google.com/specimen/Silkscreen) by The Silkscreen Project Authors (Jason Kottke), under the SIL Open Font License (`pixel-travel-pet/assets/fonts/OFL.txt`).
- Weather from [Open-Meteo](https://open-meteo.com).

*Built and tested with Claude. Bobo first flew to Taiwan in a bubble tea cup, and now it's your turn.*
