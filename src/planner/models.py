"""JSON-serializable trip plan structures for the API."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class LegOut:
    route: str
    airlines: list[str]
    duration: str
    frequency: str
    difficulty: str
    difficulty_label: str
    booking_url: str
    notes: str = ""


@dataclass
class RouteOut:
    name: str
    rank: int
    why_recommended: str
    total_travel_time: str
    typical_cost_eur: str
    reliability: str
    downsides: str
    legs: list[LegOut]


@dataclass
class HotelOut:
    name: str
    tier: str
    area: str
    why: str
    price_hint_eur: str
    booking_url: str


@dataclass
class BookingOut:
    difficulty: str
    difficulty_label: str
    book_months_ahead: int
    summary: str
    step_by_step: list[str]
    if_flights_full: list[str]
    contact: list[dict[str, str]]


@dataclass
class PlaceOut:
    name: str
    note: str = ""
    type: str = ""


@dataclass
class SuggestionOut:
    name: str
    type: str
    why: str
    best_time: str
    budget_hint: str


@dataclass
class LinkOut:
    label: str
    url: str


@dataclass
class TripPlanOut:
    origin: str = ""
    destination: str = ""
    dates: str = ""
    nights: int = 0
    budget_eur: float | None = None
    recommended_route: RouteOut | None = None
    alternative_routes: list[RouteOut] = field(default_factory=list)
    booking: BookingOut | None = None
    hotels: list[HotelOut] = field(default_factory=list)
    must_see: list[PlaceOut] = field(default_factory=list)
    compare_links: list[LinkOut] = field(default_factory=list)
    suggestions: list[SuggestionOut] = field(default_factory=list)
    note: str = ""
    error: str = ""
    mode: str = "plan"  # plan | suggestions | error

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
