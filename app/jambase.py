"""JamBase v3 client and payload normalization."""
from __future__ import annotations

from math import asin, cos, radians, sin, sqrt
from typing import Any

import httpx

from .models import Artist, Event, Pagination, Place, SearchResponse, Venue

EVENTS_URL = "https://api.data.jambase.com/v3/events"
PER_PAGE = 24


class JamBaseError(Exception):
    pass


async def fetch_events(
    http: httpx.AsyncClient,
    *,
    api_key: str,
    place: Place | None,
    radius: int,
    date_from: str | None,
    date_to: str | None,
    page: int,
    artist: str | None = None,
) -> SearchResponse:
    params: dict[str, Any] = {"page": page, "perPage": PER_PAGE}
    if place:
        params.update(
            geoLatitude=place.lat,
            geoLongitude=place.lng,
            geoRadiusAmount=radius,
            geoRadiusUnits="mi",
        )
    if artist:
        params["artistName"] = artist
    if date_from:
        params["eventDateFrom"] = date_from
    if date_to:
        params["eventDateTo"] = date_to

    try:
        resp = await http.get(
            EVENTS_URL, params=params, headers={"Authorization": f"Bearer {api_key}"}
        )
        data = resp.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise JamBaseError(f"JamBase unreachable: {exc}") from exc

    if resp.status_code != 200 or not data.get("success", False):
        errors = data.get("errors") or [{}]
        message = errors[0].get("message") or f"HTTP {resp.status_code}"
        # JamBase echoes the key in error messages
        raise JamBaseError(message.replace(api_key, "•••"))

    events = sorted(
        (normalize_event(raw, place) for raw in data.get("events", [])),
        key=lambda e: e.start_date,
    )
    raw_pg = data.get("pagination") or {}
    pagination = Pagination(
        page=raw_pg.get("page", page),
        per_page=raw_pg.get("perPage", PER_PAGE),
        total_items=raw_pg.get("totalItems"),
        total_pages=raw_pg.get("totalPages"),
    )
    return SearchResponse(source="live", location=place, events=events, pagination=pagination)


def normalize_event(raw: dict, place: Place | None) -> Event:
    venue = _venue(raw.get("location") or {})
    artists = _artists(raw.get("performer") or [])
    ticket_url, price_min, currency = _offers(raw.get("offers") or [])
    if price_min is None and raw.get("isAccessibleForFree") is True:
        price_min = 0.0

    genres: list[str] = []
    for artist in artists:
        for genre in artist.genres:
            if genre not in genres:
                genres.append(genre)

    distance = None
    if place and venue.lat is not None and venue.lng is not None:
        distance = round(haversine_mi(place.lat, place.lng, venue.lat, venue.lng), 1)

    name = raw.get("name") or (artists[0].name if artists else "Untitled event")
    start_date = raw.get("startDate") or ""
    return Event(
        id=str(raw.get("identifier") or f"{name}:{start_date}"),
        name=name,
        url=raw.get("url"),
        image=_image_url(raw.get("image")) or (artists[0].image if artists else None),
        start_date=start_date,
        door_time=raw.get("doorTime") or raw.get("x-doorTime"),
        status=_status(raw.get("eventStatus")),
        venue=venue,
        artists=artists,
        genres=genres[:6],
        ticket_url=ticket_url,
        price_min=price_min,
        price_currency=currency,
        distance_mi=distance,
    )


def _venue(loc: dict) -> Venue:
    addr = loc.get("address") or {}
    geo = loc.get("geo") or addr.get("geo") or {}
    region = addr.get("addressRegion")
    if isinstance(region, dict):
        region = region.get("alternateName") or region.get("name")
    return Venue(
        name=loc.get("name") or "Unknown venue",
        street=addr.get("streetAddress"),
        city=addr.get("addressLocality"),
        region=region if isinstance(region, str) else None,
        lat=_number(geo.get("latitude")),
        lng=_number(geo.get("longitude")),
    )


def _artists(performers: list) -> list[Artist]:
    artists = []
    for i, p in enumerate(performers):
        if not isinstance(p, dict):
            continue
        headliner = p.get("x-isHeadliner")
        if headliner is None:
            rank = p.get("x-performanceRank")
            headliner = (rank == 1) if rank is not None else i == 0
        artists.append(
            Artist(
                name=p.get("name") or "Unknown artist",
                image=_image_url(p.get("image")),
                genres=[g.lower() for g in p.get("genre") or [] if isinstance(g, str)],
                is_headliner=bool(headliner),
            )
        )
    return artists


def _offers(offers: list) -> tuple[str | None, float | None, str | None]:
    ticket_url: str | None = None
    best: tuple[float, str | None] | None = None
    for offer in offers:
        if not isinstance(offer, dict):
            continue
        url = offer.get("url")
        if url and ticket_url is None:
            ticket_url = url
        spec = offer.get("priceSpecification") or {}
        price = _number(spec.get("minPrice"))
        if price is None:
            price = _number(spec.get("price"))
        if price is not None and price >= 0 and (best is None or price < best[0]):
            best = (price, spec.get("priceCurrency"))
    if best is None:
        return ticket_url, None, None
    return ticket_url, best[0], best[1]


def _status(value: Any) -> str:
    # "https://schema.org/EventCancelled" -> "cancelled"
    if not isinstance(value, str) or not value:
        return "scheduled"
    status = value.rsplit("/", 1)[-1].lower()
    if status.startswith("event"):
        status = status[len("event"):]
    return status or "scheduled"


def _image_url(value: Any) -> str | None:
    if isinstance(value, str):
        return value or None
    if isinstance(value, dict):
        return value.get("url") or None
    if isinstance(value, list) and value:
        return _image_url(value[0])
    return None


def _number(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            return None
    return None


def haversine_mi(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    lat1, lng1, lat2, lng2 = map(radians, (lat1, lng1, lat2, lng2))
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lng2 - lng1) / 2) ** 2
    return 3958.8 * 2 * asin(sqrt(a))
