"""City name or "lat,lng" -> coordinates, via Open-Meteo (no key needed)."""
from __future__ import annotations

import re

import httpx

from .models import Place

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
ZIP_URL = "https://api.zippopotam.us/us/{code}"
_LATLNG = re.compile(r"^\s*(-?\d{1,3}(?:\.\d+)?)\s*,\s*(-?\d{1,3}(?:\.\d+)?)\s*$")
_US_ZIP = re.compile(r"^\s*(\d{5})\s*$")


class GeocodeError(Exception):
    pass


async def geocode(http: httpx.AsyncClient, query: str) -> Place:
    if match := _LATLNG.match(query):
        lat, lng = float(match.group(1)), float(match.group(2))
        return Place(name=f"{lat:.3f}, {lng:.3f}", lat=lat, lng=lng)

    if match := _US_ZIP.match(query):
        return await _zip(http, match.group(1))

    try:
        resp = await http.get(
            GEOCODE_URL,
            params={"name": query, "count": 1, "language": "en", "format": "json"},
        )
        resp.raise_for_status()
        data = resp.json()
    except httpx.HTTPError as exc:
        raise GeocodeError(f"Geocoding service unavailable: {exc}") from exc

    results = data.get("results") or []
    if not results:
        raise GeocodeError(
            f"Couldn't find \"{query}\" — try a city name like \"Austin\" or coordinates like \"30.27,-97.74\"."
        )

    top = results[0]
    label = ", ".join(
        part for part in (top.get("name"), top.get("admin1"), top.get("country_code")) if part
    )
    return Place(name=label, lat=top["latitude"], lng=top["longitude"])


async def _zip(http: httpx.AsyncClient, code: str) -> Place:
    try:
        resp = await http.get(ZIP_URL.format(code=code))
        if resp.status_code == 404:
            raise GeocodeError(f'Zip code "{code}" not found.')
        resp.raise_for_status()
        data = resp.json()
    except httpx.HTTPError as exc:
        raise GeocodeError(f"Geocoding service unavailable: {exc}") from exc

    place = data["places"][0]
    return Place(
        name=f"{place['place name']}, {place['state abbreviation']} {code}",
        lat=float(place["latitude"]),
        lng=float(place["longitude"]),
    )
