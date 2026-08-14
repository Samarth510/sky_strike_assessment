"""Sample events served when no valid JamBase key is available.

Stored in raw JamBase format and run through the normal normalizer.
Dates are set relative to today so the demo never goes stale.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta

from .jambase import normalize_event
from .models import Pagination, Place, SearchResponse

DEMO_PLACE = Place(name="Austin, Texas, US", lat=30.2672, lng=-97.7431)


def _img(seed: str) -> str:
    return f"https://picsum.photos/seed/{seed}/640/400"


# (days_from_now, hour, raw JamBase-shaped event)
_RAW: list[tuple[int, int, dict]] = [
    (0, 21, {
        "identifier": "demo:1", "name": "Neon Cactus",
        "url": "https://www.jambase.com", "image": _img("neoncactus"),
        "eventStatus": "scheduled", "doorTime": "20:00",
        "location": {"name": "Mohawk", "address": {
            "streetAddress": "912 Red River St", "addressLocality": "Austin",
            "addressRegion": {"alternateName": "TX"}},
            "geo": {"latitude": 30.2696, "longitude": -97.7365}},
        "performer": [
            {"name": "Neon Cactus", "genre": ["Indie Rock", "Psych"], "x-performanceRank": 1, "image": _img("neoncactus")},
            {"name": "Cassette Summer", "genre": ["Garage Rock"], "x-performanceRank": 2},
        ],
        "offers": [{"url": "https://www.jambase.com", "priceSpecification": {"price": 28, "priceCurrency": "USD"}}],
    }),
    (0, 19, {
        "identifier": "demo:2", "name": "Juniper & the Vines",
        "url": "https://www.jambase.com", "image": _img("juniper"),
        "eventStatus": "scheduled", "doorTime": "18:00",
        "location": {"name": "Continental Club", "address": {
            "streetAddress": "1315 S Congress Ave", "addressLocality": "Austin",
            "addressRegion": {"alternateName": "TX"}},
            "geo": {"latitude": 30.2469, "longitude": -97.7529}},
        "performer": [{"name": "Juniper & the Vines", "genre": ["Americana", "Folk"], "x-performanceRank": 1, "image": _img("juniper")}],
        "offers": [{"url": "https://www.jambase.com", "priceSpecification": {"price": 12, "priceCurrency": "USD"}}],
    }),
    (1, 20, {
        "identifier": "demo:3", "name": "Bayou Brass Collective",
        "url": "https://www.jambase.com", "image": _img("bayoubrass"),
        "eventStatus": "scheduled", "doorTime": "19:00",
        "location": {"name": "Antone's Nightclub", "address": {
            "streetAddress": "305 E 5th St", "addressLocality": "Austin",
            "addressRegion": {"alternateName": "TX"}},
            "geo": {"latitude": 30.2664, "longitude": -97.7446}},
        "performer": [
            {"name": "Bayou Brass Collective", "genre": ["Brass Band", "Funk"], "x-performanceRank": 1, "image": _img("bayoubrass")},
            {"name": "Second Line Society", "genre": ["Jazz"], "x-performanceRank": 2},
        ],
        "offers": [{"url": "https://www.jambase.com", "priceSpecification": {"price": 22, "priceCurrency": "USD"}}],
    }),
    (2, 22, {
        "identifier": "demo:4", "name": "MOONGLOW",
        "url": "https://www.jambase.com", "image": _img("moonglow"),
        "eventStatus": "scheduled", "doorTime": "21:30",
        "location": {"name": "Empire Control Room", "address": {
            "streetAddress": "606 E 7th St", "addressLocality": "Austin",
            "addressRegion": {"alternateName": "TX"}},
            "geo": {"latitude": 30.2679, "longitude": -97.7383}},
        "performer": [{"name": "MOONGLOW", "genre": ["Synthwave", "Electronic"], "x-performanceRank": 1, "image": _img("moonglow")}],
        "offers": [{"url": "https://www.jambase.com", "priceSpecification": {"price": 30, "priceCurrency": "USD"}}],
    }),
    (3, 20, {
        "identifier": "demo:5", "name": "Iron Bluebonnet",
        "url": "https://www.jambase.com",
        "eventStatus": "scheduled", "doorTime": "19:00",
        "location": {"name": "Broken Spoke", "address": {
            "streetAddress": "3201 S Lamar Blvd", "addressLocality": "Austin",
            "addressRegion": {"alternateName": "TX"}},
            "geo": {"latitude": 30.2280, "longitude": -97.7770}},
        "performer": [{"name": "Iron Bluebonnet", "genre": ["Country", "Honky Tonk"], "x-performanceRank": 1}],
        "offers": [{"url": "https://www.jambase.com", "priceSpecification": {"price": 0, "priceCurrency": "USD"}}],
    }),
    (3, 21, {
        "identifier": "demo:6", "name": "Static Parade",
        "url": "https://www.jambase.com", "image": _img("staticparade"),
        "eventStatus": "https://schema.org/EventCancelled", "doorTime": "20:00",
        "location": {"name": "Scoot Inn", "address": {
            "streetAddress": "1308 E 4th St", "addressLocality": "Austin",
            "addressRegion": {"alternateName": "TX"}},
            "geo": {"latitude": 30.2621, "longitude": -97.7215}},
        "performer": [{"name": "Static Parade", "genre": ["Punk"], "x-performanceRank": 1, "image": _img("staticparade")}],
        "offers": [{"url": "https://www.jambase.com", "priceSpecification": {"price": 18, "priceCurrency": "USD"}}],
    }),
    (4, 20, {
        "identifier": "demo:7", "name": "The Wandering Choir",
        "url": "https://www.jambase.com", "image": _img("wanderingchoir"),
        "eventStatus": "scheduled", "doorTime": "19:00",
        "location": {"name": "Paramount Theatre", "address": {
            "streetAddress": "713 Congress Ave", "addressLocality": "Austin",
            "addressRegion": {"alternateName": "TX"}},
            "geo": {"latitude": 30.2690, "longitude": -97.7420}},
        "performer": [{"name": "The Wandering Choir", "genre": ["Folk", "Chamber Pop"], "x-performanceRank": 1, "image": _img("wanderingchoir")}],
        "offers": [{"url": "https://www.jambase.com", "priceSpecification": {"price": 45, "priceCurrency": "USD"}}],
    }),
    (5, 22, {
        "identifier": "demo:8", "name": "Violet Motel",
        "url": "https://www.jambase.com", "image": _img("violetmotel"),
        "eventStatus": "scheduled", "doorTime": "21:00",
        "location": {"name": "Hotel Vegas", "address": {
            "streetAddress": "1502 E 6th St", "addressLocality": "Austin",
            "addressRegion": {"alternateName": "TX"}},
            "geo": {"latitude": 30.2600, "longitude": -97.7188}},
        "performer": [{"name": "Violet Motel", "genre": ["Dream Pop", "Shoegaze"], "x-performanceRank": 1, "image": _img("violetmotel")}],
        "offers": [{"url": "https://www.jambase.com", "priceSpecification": {"price": 15, "priceCurrency": "USD"}}],
    }),
    (6, 23, {
        "identifier": "demo:9", "name": "DJ Hexagon",
        "url": "https://www.jambase.com",
        "eventStatus": "https://schema.org/EventPostponed", "doorTime": "22:00",
        "location": {"name": "Empire Control Room", "address": {
            "streetAddress": "606 E 7th St", "addressLocality": "Austin",
            "addressRegion": {"alternateName": "TX"}},
            "geo": {"latitude": 30.2679, "longitude": -97.7383}},
        "performer": [{"name": "DJ Hexagon", "genre": ["House", "Techno"], "x-performanceRank": 1}],
        "offers": [{"url": "https://www.jambase.com", "priceSpecification": {"price": 25, "priceCurrency": "USD"}}],
    }),
    (7, 20, {
        "identifier": "demo:10", "name": "Crimson Skyline",
        "url": "https://www.jambase.com", "image": _img("crimsonskyline"),
        "eventStatus": "scheduled", "doorTime": "18:30",
        "location": {"name": "Stubb's Waller Creek Amphitheater", "address": {
            "streetAddress": "801 Red River St", "addressLocality": "Austin",
            "addressRegion": {"alternateName": "TX"}},
            "geo": {"latitude": 30.2688, "longitude": -97.7361}},
        "performer": [
            {"name": "Crimson Skyline", "genre": ["Alt Rock"], "x-performanceRank": 1, "image": _img("crimsonskyline")},
            {"name": "Glass Antlers", "genre": ["Indie Rock"], "x-performanceRank": 2},
        ],
        "offers": [{"url": "https://www.jambase.com", "priceSpecification": {"price": 38, "priceCurrency": "USD"}}],
    }),
    (9, 19, {
        "identifier": "demo:11", "name": "Silver Sparrow Quartet",
        "url": "https://www.jambase.com", "image": _img("silversparrow"),
        "eventStatus": "scheduled", "doorTime": "18:00",
        "location": {"name": "ACL Live at The Moody Theater", "address": {
            "streetAddress": "310 Willie Nelson Blvd", "addressLocality": "Austin",
            "addressRegion": {"alternateName": "TX"}},
            "geo": {"latitude": 30.2653, "longitude": -97.7473}},
        "performer": [{"name": "Silver Sparrow Quartet", "genre": ["Jazz"], "x-performanceRank": 1, "image": _img("silversparrow")}],
        "offers": [{"url": "https://www.jambase.com", "priceSpecification": {"price": 55, "priceCurrency": "USD"}}],
    }),
    (11, 21, {
        "identifier": "demo:12", "name": "Aurora Fields",
        "url": "https://www.jambase.com", "image": _img("aurorafields"),
        "eventStatus": "scheduled", "doorTime": "20:00",
        "location": {"name": "The Far Out Lounge", "address": {
            "streetAddress": "8504 S Congress Ave", "addressLocality": "Austin",
            "addressRegion": {"alternateName": "TX"}},
            "geo": {"latitude": 30.1690, "longitude": -97.7906}},
        "performer": [{"name": "Aurora Fields", "genre": ["Ambient", "Electronic"], "x-performanceRank": 1, "image": _img("aurorafields")}],
        "offers": [{"url": "https://www.jambase.com", "priceSpecification": {"price": 20, "priceCurrency": "USD"}}],
    }),
]


def demo_response(
    notice: str,
    date_from: str | None = None,
    date_to: str | None = None,
    artist: str | None = None,
) -> SearchResponse:
    today = date.today()
    events = []
    for days_ahead, hour, raw in _RAW:
        event_date = today + timedelta(days=days_ahead)
        raw = {**raw, "startDate": datetime(
            event_date.year, event_date.month, event_date.day, hour
        ).isoformat()}
        events.append(normalize_event(raw, DEMO_PLACE))

    if date_from:
        events = [e for e in events if e.start_date[:10] >= date_from]
    if date_to:
        events = [e for e in events if e.start_date[:10] <= date_to]
    if artist:
        needle = artist.lower()
        events = [e for e in events if any(needle in a.name.lower() for a in e.artists)]
    events.sort(key=lambda e: e.start_date)

    return SearchResponse(
        source="demo",
        notice=notice,
        location=DEMO_PLACE,
        events=events,
        pagination=Pagination(page=1, total_items=len(events), total_pages=1),
    )
