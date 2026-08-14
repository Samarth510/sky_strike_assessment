# Pulse

A small app for finding upcoming live music near you. Search by city, US zip code, coordinates, your current location, or artist. Results show artist, venue, distance, time, and price; clicking a card opens the full lineup, address, and ticket links.

Backend: Python FastAPI. Frontend: React (Vite). Data: JamBase API.

## Setup

Requires Python 3.11+ and Node 18+.

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

cd frontend
npm install
npm run build
cd ..

uvicorn app.main:app --port 8000
```

Open http://127.0.0.1:8000. One server serves both the API and the UI.

## API key

Copy `.env.example` to `.env` and add your JamBase key.

Without a key the app runs on bundled demo data and shows a banner saying so. It also falls back to demo data if the key expires or JamBase is unreachable.

## Development

```bash
uvicorn app.main:app --reload --port 8000    # terminal 1
cd frontend && npm run dev                   # terminal 2, http://localhost:5173
```

## Tests

```bash
python -m pytest
```

## API

```
GET /api/events?location=Austin&radius=25&artist=Phish&date_from=2026-08-14&date_to=2026-08-16&page=1
```

`location` is a city name, US zip code, or `"lat,lng"`. `artist` is optional; pass either or both. Interactive docs at `/docs`.

## Time spent

About 1.5 hours. See [WRITEUP.md](WRITEUP.md) for decisions and tradeoffs.
