"""FastAPI app serving the events API and the built React UI."""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .cache import TTLCache
from .demo import demo_response
from .geocode import GeocodeError, geocode
from .jambase import JamBaseError, fetch_events
from .models import SearchResponse

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

CACHE = TTLCache(ttl_seconds=300)
DIST_DIR = ROOT_DIR / "frontend" / "dist"


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.http = httpx.AsyncClient(timeout=12)
    yield
    await app.state.http.aclose()


app = FastAPI(
    title="Pulse API",
    description="Local live-music discovery, powered by JamBase.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/events", response_model=SearchResponse)
async def search_events(
    location: str | None = Query(None, description='City name, US zip, or "lat,lng"'),
    artist: str | None = Query(None, description="Artist name"),
    radius: int = Query(25, ge=1, le=150, description="Search radius in miles"),
    date_from: str | None = Query(None, pattern=r"^\d{4}-\d{2}-\d{2}$"),
    date_to: str | None = Query(None, pattern=r"^\d{4}-\d{2}-\d{2}$"),
    page: int = Query(1, ge=1),
) -> SearchResponse:
    location = (location or "").strip()
    artist = (artist or "").strip() or None
    if not location and not artist:
        raise HTTPException(status_code=400, detail="Provide a location or an artist.")

    api_key = os.getenv("JAMBASE_API_KEY", "").strip()
    if not api_key:
        return demo_response(
            "No JAMBASE_API_KEY set — showing sample events for Austin, TX.",
            date_from, date_to, artist,
        )

    cache_key = (location.lower(), artist and artist.lower(), radius, date_from, date_to, page)
    if (cached := CACHE.get(cache_key)) is not None:
        return cached

    place = None
    if location:
        try:
            place = await geocode(app.state.http, location)
        except GeocodeError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    try:
        result = await fetch_events(
            app.state.http,
            api_key=api_key,
            place=place,
            radius=radius,
            date_from=date_from,
            date_to=date_to,
            page=page,
            artist=artist,
        )
    except JamBaseError as exc:
        # bad key or JamBase down: fall back to demo data with a notice
        return demo_response(
            f"JamBase said: {exc} — showing sample events for Austin, TX instead.",
            date_from, date_to, artist,
        )

    CACHE.set(cache_key, result)
    return result


if DIST_DIR.exists():
    app.mount("/", StaticFiles(directory=DIST_DIR, html=True), name="ui")
else:
    @app.get("/")
    def root() -> dict:
        return {
            "message": "UI not built yet. Run `npm install && npm run build` in frontend/, "
                       "then reload — or use the Vite dev server (see README)."
        }
