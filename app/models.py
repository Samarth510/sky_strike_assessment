from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel


class Place(BaseModel):
    name: str
    lat: float
    lng: float


class Artist(BaseModel):
    name: str
    image: Optional[str] = None
    genres: list[str] = []
    is_headliner: bool = False


class Venue(BaseModel):
    name: str
    street: Optional[str] = None
    city: Optional[str] = None
    region: Optional[str] = None
    lat: Optional[float] = None
    lng: Optional[float] = None


class Event(BaseModel):
    id: str
    name: str
    url: Optional[str] = None
    image: Optional[str] = None
    start_date: str  # ISO 8601, venue-local time
    door_time: Optional[str] = None
    status: str = "scheduled"  # scheduled | cancelled | postponed | rescheduled
    venue: Venue
    artists: list[Artist] = []
    genres: list[str] = []
    ticket_url: Optional[str] = None
    price_min: Optional[float] = None
    price_currency: Optional[str] = None
    distance_mi: Optional[float] = None


class Pagination(BaseModel):
    page: int = 1
    per_page: int = 24
    total_items: Optional[int] = None
    total_pages: Optional[int] = None


class SearchResponse(BaseModel):
    source: Literal["live", "demo"]
    notice: Optional[str] = None
    location: Optional[Place] = None
    events: list[Event]
    pagination: Pagination = Pagination()
