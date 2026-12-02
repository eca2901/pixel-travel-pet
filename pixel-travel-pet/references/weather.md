# Weather: scheduled MET Norway check (pet links with page features)

Use this only for `EXTRAS.weather = 'db'`: a pet link with page features, where Open-Meteo can't work because pet links can't reach outside websites, and the traveller picked Weather in the extras offer.
A file pet where Open-Meteo works already has `'fetch'` from the build and needs none of this.

The pet reads one database document, `weather/latest`, and uses it for:
- the forecast icon on the screen
- each day's forecast in the plan
- the umbrella, jacket, beanie and shades outfits
- the rain question

Nothing writes this document in a new pet, so a scheduled task has to.
The traveller has already said yes in the extras step.

## The document
```json
{
  "updated": "2026-12-05T06:41:00+07:00",
  "src": "MET Norway",
  "cities": {
    "Hanoi": { "2026-12-18": { "icon": "part", "lo": 16, "hi": 22, "rain": 20, "text": "Partly cloudy" } }
  },
  "tips": { "2026-12-19": "Rain after 3pm: swap Hoan Kiem walk and the museum" }
}
```
- **City names must match** the `DAYS` city names and the home name used by `wxCity()` exactly.
- `icon` is one of `sun part cloud rain storm fog`. Snow uses `cloud`.
- `rain` is 0–100.

## Scheduled task
Create it with the scheduling tool, for example `create_trigger`:
- **cron:** `CRON_TZ=<destination tz> 41 6,12,18 * <months from 2 weeks before to trip end> *`
- **push notifications:** on

Use this as the task's prompt, filling in the `<...>` parts:

```
Update the weather for the <Pet name> travel pet (link <id>).
Use ONLY MET Norway via WebFetch: https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=<lat>&lon=<lon>
Places: <Home name> (<lat>,<lon>), <City 1> (<lat>,<lon>), <City 2> (...).
Only fetch a place if a trip date (or, for home, a date up to arrival on <arrival date>) is within the next 10 days. Skip dates outside the forecast.
For each place and date, using local time <tz>:
- lo/hi: min and max air_temperature over the day, rounded.
- icon: the most common symbol_code between 07:00 and 21:00, mapped: clearsky/fair → sun, partlycloudy → part, cloudy → cloud, fog → fog, *rain*/*sleet* → rain, *thunder* → storm, *snow* → cloud.
- rain: percent of hours 07:00–21:00 with precipitation_amount ≥ 0.1 mm, rounded to 10.
- text: 2–4 words, e.g. "Showers late", "Sunny and warm".
Read the current doc weather/latest first and keep other dates. Write the whole doc back with db_write (doc weather/latest), with updated = now and src = "MET Norway".
tips: for trip dates with rain ≥ 60, write one short line suggesting which planned outdoor stop to move, using the plan in the pet's DAYS (read the published pet). Otherwise no tip.
At 12:00 and 18:00, only send a notification if something changed meaningfully (rain up or down by 30+, or the icon changed). At 06:00, send a one-line summary for today.
```

If the scheduling tool isn't available, weather isn't available for this pet. Don't offer it. If the traveller asks, say so in one line. Don't switch to `'fetch'` on a pet link with page features, because it can't reach Open-Meteo.
