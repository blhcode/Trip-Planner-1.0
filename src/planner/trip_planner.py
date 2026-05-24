"""Orchestrates web search and curated travel knowledge — no AI or paid APIs."""

from __future__ import annotations

from datetime import date, timedelta

from src.agent.tools import attractions
from src.planner.models import (
    BookingOut,
    HotelOut,
    LegOut,
    LinkOut,
    PlaceOut,
    RouteOut,
    TripPlanOut,
)
from src.planner.parser import parse_query
from src.planner.suggestions import get_suggestions
from src.planner.travel_guide import BookingGuide, FlightLeg, HotelPick, RouteOption, get_recommendations
from src.providers import search_links

DIFFICULTY = {
    "easy": "Easy — plenty of seats",
    "moderate": "Moderate — book a few months ahead",
    "hard": "Hard — limited seats, book early",
    "very_hard": "Very hard — may need packages or waitlist",
}

MISSING_ORIGIN = "Please mention departure city (e.g. \"Plan a week in Lisbon from Sydney\")."


class TripPlanner:
    async def plan(self, query: str, header_origin: str | None = None) -> TripPlanOut:
        intent = parse_query(query)
        origin = intent.origin or (header_origin.strip() if header_origin and header_origin.strip() else None)

        # Holiday inspiration — no departure city needed
        if intent.wants_suggestions and not intent.destination:
            suggestions = get_suggestions(interests=intent.interests)
            note = "Pick a destination, then ask again with your departure city — e.g. \"Plan a week in Lisbon from Sydney\"."
            if intent.interests:
                note = f"Filtered for {intent.interests}. " + note
            return TripPlanOut(
                mode="suggestions",
                suggestions=suggestions,
                note=note,
            )

        if not intent.destination:
            return TripPlanOut(
                mode="error",
                error="Please mention where you want to go, or ask me to suggest holiday destinations.",
            )

        if not origin:
            return TripPlanOut(
                mode="error",
                destination=intent.destination,
                error=MISSING_ORIGIN,
            )

        dest = intent.destination
        depart = intent.departure_date or (date.today() + timedelta(days=42)).isoformat()
        nights = intent.nights or 7
        d0 = date.fromisoformat(depart)
        check_out = intent.return_date or (d0 + timedelta(days=nights)).isoformat()
        return_date = intent.return_date

        guide = get_recommendations(origin, dest)
        display = guide["display_name"]
        routes: list[RouteOption] = guide.get("routes") or []
        hotels_raw: list[HotelPick] = guide.get("hotels") or []
        booking_raw: BookingGuide | None = guide.get("booking")

        places_data = await attractions.find_places_of_interest(dest, interests=intent.interests)
        curated = places_data.get("curated_highlights") or [] if isinstance(places_data, dict) else []

        links_raw = search_links.build_all_links(origin, dest, depart, return_date, depart, check_out)

        return TripPlanOut(
            mode="plan",
            origin=origin,
            destination=display,
            dates=f"{depart} → {check_out}",
            nights=nights,
            budget_eur=intent.budget_eur,
            recommended_route=_route_to_out(routes[0]) if routes else None,
            alternative_routes=[_route_to_out(r) for r in routes[1:]],
            booking=_booking_to_out(booking_raw) if booking_raw else None,
            hotels=[_hotel_to_out(h) for h in hotels_raw],
            must_see=[
                PlaceOut(name=p.get("name", ""), note=p.get("note", ""), type=p.get("type", ""))
                for p in curated[:8]
            ],
            compare_links=[LinkOut(label=k, url=v) for k, v in links_raw.items()],
            note=_context_note(dest, display),
        )


def _context_note(dest: str, display: str) -> str:
    if dest.lower() == "greenland" and "ilulissat" not in display.lower():
        return "Most Greenland trips hub through Ilulissat (icebergs) or Nuuk (capital). Route below uses the most reliable path."
    return ""


def _leg_to_out(leg: FlightLeg) -> LegOut:
    return LegOut(
        route=leg.route,
        airlines=leg.airlines,
        duration=leg.duration,
        frequency=leg.frequency,
        difficulty=leg.difficulty,
        difficulty_label=DIFFICULTY.get(leg.difficulty, leg.difficulty),
        booking_url=leg.booking_url,
        notes=leg.notes,
    )


def _route_to_out(route: RouteOption) -> RouteOut:
    return RouteOut(
        name=route.name,
        rank=route.rank,
        why_recommended=route.why_recommended,
        total_travel_time=route.total_travel_time,
        typical_cost_eur=route.typical_cost_eur,
        reliability=route.reliability,
        downsides=route.downsides,
        legs=[_leg_to_out(l) for l in route.legs],
    )


def _hotel_to_out(h: HotelPick) -> HotelOut:
    return HotelOut(
        name=h.name,
        tier=h.tier,
        area=h.area,
        why=h.why,
        price_hint_eur=h.price_hint_eur,
        booking_url=h.booking_url,
    )


def _booking_to_out(b: BookingGuide) -> BookingOut:
    return BookingOut(
        difficulty=b.difficulty,
        difficulty_label=DIFFICULTY.get(b.difficulty, b.difficulty),
        book_months_ahead=b.book_months_ahead,
        summary=b.summary,
        step_by_step=[s.lstrip("0123456789. ") for s in b.step_by_step],
        if_flights_full=b.if_flights_full,
        contact=b.contact,
    )
