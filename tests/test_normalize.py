from app.demo import demo_response
from app.jambase import _status, haversine_mi, normalize_event
from app.models import Place

CENTER = Place(name="Austin, TX", lat=30.2672, lng=-97.7431)

SAMPLE_RAW = {
    "identifier": "jambase:123",
    "name": "Test Fest",
    "url": "https://www.jambase.com/show/123",
    "image": "https://example.com/event.jpg",
    "eventStatus": "https://schema.org/EventCancelled",
    "startDate": "2026-09-01T20:00:00",
    "doorTime": "19:00",
    "location": {
        "name": "Mohawk",
        "address": {
            "streetAddress": "912 Red River St",
            "addressLocality": "Austin",
            "addressRegion": {"name": "Texas", "alternateName": "TX"},
        },
        "geo": {"latitude": 30.2696, "longitude": -97.7365},
    },
    "performer": [
        {"name": "Headliner Band", "genre": ["Indie Rock", "Psych"], "x-performanceRank": 1,
         "image": {"url": "https://example.com/artist.jpg"}},
        {"name": "Opener", "genre": ["indie rock"], "x-performanceRank": 2},
    ],
    "offers": [
        {"url": "https://tickets.example.com", "priceSpecification": {"price": 35, "priceCurrency": "USD"}},
        {"url": "https://resale.example.com", "priceSpecification": {"price": 55, "priceCurrency": "USD"}},
    ],
}


def test_normalize_full_event():
    event = normalize_event(SAMPLE_RAW, CENTER)
    assert event.id == "jambase:123"
    assert event.name == "Test Fest"
    assert event.status == "cancelled"
    assert event.venue.name == "Mohawk"
    assert event.venue.region == "TX"
    assert event.door_time == "19:00"
    assert event.price_min == 35  # cheapest offer
    assert event.ticket_url == "https://tickets.example.com"
    assert event.genres == ["indie rock", "psych"]
    assert event.artists[0].is_headliner and not event.artists[1].is_headliner
    assert event.distance_mi is not None and event.distance_mi < 1.0


def test_normalize_sparse_event_does_not_crash():
    event = normalize_event({"name": "Mystery Show"}, CENTER)
    assert event.name == "Mystery Show"
    assert event.status == "scheduled"
    assert event.venue.name == "Unknown venue"
    assert event.price_min is None and event.distance_mi is None


def test_status_variants():
    assert _status("https://schema.org/EventPostponed") == "postponed"
    assert _status("cancelled") == "cancelled"
    assert _status(None) == "scheduled"
    assert _status("") == "scheduled"


def test_haversine_sanity():
    assert haversine_mi(30.0, -97.0, 30.0, -97.0) == 0
    assert abs(haversine_mi(30.0, -97.0, 31.0, -97.0) - 69) < 1  # 1 deg lat ~ 69 mi


def test_v3_realworld_quirks():
    # live API returns string prices, empty strings, explicit headliner flags
    raw = {
        "name": "Quirky Show",
        "doorTime": "",
        "performer": [
            {"name": "Opener Listed First", "x-isHeadliner": False, "x-performanceRank": 2},
            {"name": "Real Headliner", "x-isHeadliner": True, "x-performanceRank": 1},
        ],
        "offers": [
            {"priceSpecification": {"minPrice": "", "maxPrice": "", "price": "141.70", "priceCurrency": "USD"}},
            {"priceSpecification": {}},
        ],
    }
    event = normalize_event(raw, CENTER)
    assert event.price_min == 141.70
    assert event.door_time is None
    assert [a.is_headliner for a in event.artists] == [False, True]

    free = normalize_event({"name": "Free Show", "isAccessibleForFree": True}, CENTER)
    assert free.price_min == 0


def test_no_place_means_no_distance():
    event = normalize_event(SAMPLE_RAW, None)
    assert event.distance_mi is None


def test_demo_artist_filter():
    result = demo_response("demo", artist="neon")
    assert result.events
    assert all(any("neon" in a.name.lower() for a in e.artists) for e in result.events)


def test_demo_response_sorted_and_filterable():
    full = demo_response("demo")
    dates = [e.start_date for e in full.events]
    assert dates == sorted(dates)
    assert full.source == "demo" and len(full.events) > 0

    today_only = demo_response("demo", date_from=dates[0][:10], date_to=dates[0][:10])
    assert all(e.start_date[:10] == dates[0][:10] for e in today_only.events)
    assert len(today_only.events) < len(full.events)
