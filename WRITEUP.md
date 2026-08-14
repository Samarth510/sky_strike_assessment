# Writeup

Time spent: about 1.5 hours.

## Technology choices

- FastAPI for the backend (required). Async HTTP for the JamBase and geocoding calls, Pydantic models for the response shape, interactive docs at `/docs` for free.
- React with Vite for the UI. The page has real state (search, date presets, genre filters, a detail modal), which is easier to manage in React than in plain JS. The production build is served by FastAPI, so the app runs as one process.
- Plain CSS, no UI library. Keeps dependencies small.
- No database. A 5-minute in-memory cache is enough here.

## Backend / API design

- One endpoint: `GET /api/events?location&artist&radius&date_from&date_to&page`. Location is a city name (geocoded server-side with Open-Meteo), a US zip code (zippopotam.us), or raw `"lat,lng"`. Artist is optional and can be used alone to search an artist's shows anywhere. Doing this server-side keeps the JamBase key out of the client.
- `app/jambase.py` normalizes JamBase's schema.org payload into a small DTO the UI binds to directly, adding derived fields: distance from the search point, cleaned status, deduped genres, cheapest ticket price. Parsing is defensive, so missing or malformed fields never fail a search.
- If the key is missing or invalid, or JamBase is down, the API returns bundled demo data with a `notice` the UI shows as a banner. Demo data is stored in raw JamBase format and goes through the same normalizer as live data.
- Tests cover the normalization layer (full, sparse, and malformed payloads), which is where the risk is.

## UI design decisions

Cards are meant to be scanned. Each one answers: who is playing, when, where and how far, how much, and whether it is still on. One line per fact, image on top, details behind a click.

- Date, price, and status are overlay badges on the image. Events without artwork get a generated gradient so the grid has no gaps.
- Relative time ("Tonight", "In 3 days") next to the start time.
- Distance in miles on every card.
- Cancelled and postponed shows stay visible, dimmed and badged.
- Genre chips are built from the current results and filter client-side.
- Search runs as you type (debounced); radius and date changes apply immediately. Results are paged, 24 at a time, with numbered page buttons.
- A near-me button uses browser geolocation. A short note under the results explains that distances are straight-line miles from the search point.
- Clicking a card opens a modal with the full lineup, address and directions link, doors time, and ticket links.
- Loading, empty, and error states. Cards are keyboard-accessible and Esc closes the modal.

## Tradeoffs

- In-memory cache: resets on restart, single process only.
- Genre filtering applies only to loaded results.
- Geocoding takes the top hit, no disambiguation.
- No frontend tests; the UI was verified manually.
- Dark theme only.

## With more time

- Map view alongside the grid.
- Venue search.
- Sort options (distance, price) in addition to date.
- Location autocomplete instead of trusting the top geocoding hit.
- Frontend tests for the date-preset and filter logic.
- Persistent cache and rate-limit backoff for real traffic.

## Self-grades

| Area | Grade | Notes |
|---|---|---|
| Code quality | A− | Typed models, defensive parsing with unit tests, small single-purpose modules. No linter config, no frontend tests. |
| Work product | A | Works end to end against live data, runs with one command, demo mode without a key, handles upstream failure. |
| Extensibility | B+ | Clear seams between client, normalizer, API, and UI. The cache and pagination would need work to scale past a single process. |
