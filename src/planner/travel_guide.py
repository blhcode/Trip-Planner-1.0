"""
Curated route, airline, hotel, and booking guidance.
No API keys — used to give specific recommendations beyond raw web search.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
from urllib.parse import quote_plus


@dataclass
class FlightLeg:
    route: str
    airlines: list[str]
    duration: str
    frequency: str
    difficulty: str  # easy | moderate | hard | very_hard
    booking_url: str
    notes: str = ""


@dataclass
class RouteOption:
    name: str
    rank: int  # 1 = recommended
    legs: list[FlightLeg]
    total_travel_time: str
    typical_cost_eur: str
    reliability: str
    why_recommended: str
    downsides: str = ""


@dataclass
class HotelPick:
    name: str
    tier: str  # budget | mid-range | upscale | expedition
    area: str
    why: str
    price_hint_eur: str
    booking_url: str


@dataclass
class BookingGuide:
    difficulty: str
    book_months_ahead: int
    summary: str
    step_by_step: list[str]
    if_flights_full: list[str]
    contact: list[dict[str, str]]


# ---------------------------------------------------------------------------
# Destination profiles (key = substring match on destination)
# ---------------------------------------------------------------------------

PROFILES: dict[str, dict[str, Any]] = {
    "ilulissat": {
        "display_name": "Ilulissat, Greenland",
        "routes_from_europe": [
            RouteOption(
                name="Via Copenhagen (best overall)",
                rank=1,
                why_recommended=(
                    "Most reliable schedule, single airline (Air Greenland) for the Greenland leg, "
                    "and the widest date choice. CPH has the most London connections."
                ),
                downsides="Two layovers; peak summer sells out 4–6 months ahead.",
                total_travel_time="12–16 h door-to-door",
                typical_cost_eur="€900–1,600 return",
                reliability="High — daily CPH–SFJ/GOH in summer",
                legs=[
                    FlightLeg(
                        route="London (LHR/LGW/STN) → Copenhagen (CPH)",
                        airlines=["British Airways", "SAS", "Norwegian", "easyJet"],
                        duration="1h 50m – 2h 15m",
                        frequency="10+ daily",
                        difficulty="easy",
                        booking_url="https://www.google.com/travel/flights?q=flights+from+London+to+Copenhagen",
                        notes="Book a layover of at least 2 h (3 h safer) for the Air Greenland connection.",
                    ),
                    FlightLeg(
                        route="Copenhagen (CPH) → Kangerlussuaq (SFJ) or Nuuk (GOH)",
                        airlines=["Air Greenland"],
                        duration="4h 30m – 5h",
                        frequency="Daily in summer, 4–5×/week shoulder",
                        difficulty="hard",
                        booking_url="https://www.airgreenland.com",
                        notes="Only Air Greenland flies this. SFJ is the main hub; some days fly via GOH.",
                    ),
                    FlightLeg(
                        route="SFJ/GOH → Ilulissat (JAV)",
                        airlines=["Air Greenland"],
                        duration="45m – 1h 15m",
                        frequency="1–3 daily in summer",
                        difficulty="moderate",
                        booking_url="https://www.airgreenland.com",
                        notes="Book as one Air Greenland ticket CPH–JAV if possible (protected connection).",
                    ),
                ],
            ),
            RouteOption(
                name="Via Reykjavik (fewer CPH options)",
                rank=2,
                why_recommended="Works well if Iceland stopover interests you; sometimes cheaper via KEF.",
                downsides="Air Greenland KEF routes are seasonal and less frequent than CPH.",
                total_travel_time="14–18 h",
                typical_cost_eur="€850–1,700 return",
                reliability="Moderate — check KEF–SFJ/JAV schedule for your dates",
                legs=[
                    FlightLeg(
                        route="London → Reykjavik (KEF)",
                        airlines=["Icelandair", "easyJet", "British Airways"],
                        duration="3h",
                        frequency="Multiple daily",
                        difficulty="easy",
                        booking_url="https://www.google.com/travel/flights?q=flights+from+London+to+Reykjavik",
                    ),
                    FlightLeg(
                        route="Reykjavik (KEF) → Ilulissat (JAV) or via Nuuk",
                        airlines=["Air Greenland", "Icelandair (seasonal partners — verify)"],
                        duration="3–6 h",
                        frequency="Seasonal, 2–4×/week",
                        difficulty="hard",
                        booking_url="https://www.airgreenland.com",
                        notes="Not all dates have direct KEF–JAV; may require overnight in Nuuk.",
                    ),
                ],
            ),
        ],
        "hotels": [
            HotelPick(
                name="Hotel Arctic",
                tier="upscale",
                area="Ilulissat waterfront",
                why="Best-known hotel; glacier views; base for boat tours to Icefjord.",
                price_hint_eur="€200–350/night",
                booking_url="https://www.booking.com/searchresults.html?ss=Hotel+Arctic+Ilulissat",
            ),
            HotelPick(
                name="Hotel Icefiord",
                tier="mid-range",
                area="Town centre",
                why="Central, good value, walking distance to harbour tours.",
                price_hint_eur="€120–200/night",
                booking_url="https://www.booking.com/searchresults.html?ss=Hotel+Icefiord+Ilulissat",
            ),
            HotelPick(
                name="Hotel Avannaa",
                tier="mid-range",
                area="Ilulissat",
                why="Smaller property; often available when Arctic is full.",
                price_hint_eur="€100–180/night",
                booking_url="https://www.booking.com/searchresults.html?ss=Hotel+Avannaa+Ilulissat",
            ),
        ],
        "booking": BookingGuide(
            difficulty="hard",
            book_months_ahead=6,
            summary=(
                "Greenland flights are capacity-limited and peak summer (Jul–Aug) sells out early. "
                "Air Greenland is the only airline for domestic/Greenland legs — you cannot shop around."
            ),
            step_by_step=[
                "1. Search CPH→JAV (or SFJ→JAV) on airgreenland.com FIRST — if no seats, try ±3 days before booking hotels.",
                "2. Book London→CPH separately only after Greenland leg is confirmed, OR book CPH–JAV as one ticket on Air Greenland (includes international feeder on some fares).",
                "3. Reserve hotels with free cancellation until flights are ticketed.",
                "4. For Icefjord boat tours, book via Disko Line / local operators 2–3 months ahead in summer.",
            ],
            if_flights_full=[
                "Try Kangerlussuaq (SFJ) instead of direct JAV — more seats, then domestic SFJ→JAV (45 min).",
                "Shift dates by 2–4 days; mid-week CPH departures often have space when weekends are full.",
                "Book via Visit Greenland packages — they hold block seats: visitgreenland.com",
                "Call Air Greenland sales (+299 34 34 34) — waitlists exist; cancellations common 2–4 weeks out.",
                "Consider Reykjavik routing if CPH is sold out (check KEF–Nuuk/Ilulissat on Air Greenland site).",
                "Package via Copenhagen tour operators (Albatros, Grönlands Rejser) who pre-buy seats.",
            ],
            contact=[
                {"name": "Air Greenland", "url": "https://www.airgreenland.com", "phone": "+299 34 34 34"},
                {"name": "Visit Greenland", "url": "https://visitgreenland.com", "phone": ""},
                {"name": "Disko Line (ferries)", "url": "https://diskoline.com", "phone": ""},
            ],
        ),
    },
    "greenland": {
        "display_name": "Greenland",
        "inherits": "ilulissat",
        "routes_from_europe": None,  # filled by inherit
        "hotels": [
            HotelPick(
                name="Hotel Hans Egede",
                tier="mid-range",
                area="Nuuk",
                why="Main hotel in capital; hub for south/west Greenland trips.",
                price_hint_eur="€150–250/night",
                booking_url="https://www.booking.com/searchresults.html?ss=Hotel+Hans+Egede+Nuuk",
            ),
            HotelPick(
                name="Hotel Arctic (Ilulissat)",
                tier="upscale",
                area="Ilulissat — Disko Bay",
                why="Best base for iceberg country; fly GOH/SFJ then JAV.",
                price_hint_eur="€200–350/night",
                booking_url="https://www.booking.com/searchresults.html?ss=Hotel+Arctic+Ilulissat",
            ),
        ],
    },
    "nuuk": {
        "display_name": "Nuuk, Greenland",
        "inherits": "ilulissat",
        "hotels": [
            HotelPick(
                name="Hotel Hans Egede",
                tier="mid-range",
                area="Nuuk centre",
                why="Default choice; walkable; most tour pickups here.",
                price_hint_eur="€150–250/night",
                booking_url="https://www.booking.com/searchresults.html?ss=Hotel+Hans+Egede+Nuuk",
            ),
            HotelPick(
                name="Hotel Nordbo",
                tier="budget",
                area="Nuuk",
                why="Apartment-style; good for longer stays.",
                price_hint_eur="€90–140/night",
                booking_url="https://www.booking.com/searchresults.html?ss=Hotel+Nordbo+Nuuk",
            ),
        ],
    },
    "lisbon": {
        "display_name": "Lisbon, Portugal",
        "routes_from_europe": [
            RouteOption(
                name="Direct flights (recommended)",
                rank=1,
                why_recommended="Many daily non-stops; competitive prices; no connection risk.",
                total_travel_time="2h 45m – 3h",
                typical_cost_eur="€80–250 return (book 6–8 weeks ahead)",
                reliability="Very high",
                legs=[
                    FlightLeg(
                        route="London → Lisbon (LIS)",
                        airlines=["TAP Air Portugal", "British Airways", "easyJet", "Ryanair"],
                        duration="2h 45m",
                        frequency="15+ daily",
                        difficulty="easy",
                        booking_url="https://www.google.com/travel/flights?q=flights+from+London+to+Lisbon",
                        notes="TAP often cheapest; BA best for Avios; easyJet/Ryanair for hand-luggage only fares.",
                    ),
                ],
            ),
        ],
        "hotels": [
            HotelPick(
                name="Memmo Alfama Hotel",
                tier="upscale",
                area="Alfama",
                why="Boutique with rooftop; heart of historic Lisbon.",
                price_hint_eur="€150–280/night",
                booking_url="https://www.booking.com/searchresults.html?ss=Memmo+Alfama+Lisbon",
            ),
            HotelPick(
                name="Brown's Central Hotel",
                tier="mid-range",
                area="Baixa",
                why="Central; metro and trams; good for first-time visitors.",
                price_hint_eur="€100–180/night",
                booking_url="https://www.booking.com/searchresults.html?ss=Brown%27s+Central+Lisbon",
            ),
            HotelPick(
                name="Hub by Premier Inn Lisbon",
                tier="budget",
                area="Various",
                why="Reliable budget chain; book early for summer.",
                price_hint_eur="€60–100/night",
                booking_url="https://www.booking.com/searchresults.html?ss=Premier+Inn+Lisbon",
            ),
        ],
        "booking": BookingGuide(
            difficulty="easy",
            book_months_ahead=2,
            summary="Standard European route — plenty of capacity. Book 6–8 weeks ahead for best fares.",
            step_by_step=[
                "1. Compare Google Flights / Skyscanner for your dates.",
                "2. Book hotels with free cancellation; Alfama/Baixa/Chiado best for sightseeing.",
                "3. Tram 28 and metro — no need for a car in central Lisbon.",
            ],
            if_flights_full=[
                "Try Gatwick or Stansted instead of Heathrow — Ryanair/easyJet add capacity.",
                "Fly to Porto (OPO) and train to Lisbon (~3 h) — often cheaper.",
                "Shift to Tue/Wed departures.",
            ],
            contact=[],
        ),
    },
    "svalbard": {
        "display_name": "Longyearbyen, Svalbard",
        "routes_from_europe": [
            RouteOption(
                name="Via Oslo (only practical route)",
                rank=1,
                why_recommended="SAS is the main carrier OSL–LYR; daily in peak season.",
                total_travel_time="6–8 h from London",
                typical_cost_eur="€400–900 return",
                reliability="High in season (Mar–Sep)",
                legs=[
                    FlightLeg(
                        route="London → Oslo (OSL)",
                        airlines=["SAS", "Norwegian", "British Airways"],
                        duration="2h 15m",
                        frequency="Multiple daily",
                        difficulty="easy",
                        booking_url="https://www.google.com/travel/flights?q=flights+from+London+to+Oslo",
                    ),
                    FlightLeg(
                        route="Oslo (OSL) → Longyearbyen (LYR)",
                        airlines=["SAS"],
                        duration="3h",
                        frequency="Daily (seasonal)",
                        difficulty="moderate",
                        booking_url="https://www.flysas.com",
                        notes="Book OSL–LYR on SAS; sometimes cheaper as London–LYR through-ticket.",
                    ),
                ],
            ),
        ],
        "hotels": [
            HotelPick(
                name="Funken Lodge",
                tier="upscale",
                area="Longyearbyen",
                why="Top-rated; aurora/midnight sun views.",
                price_hint_eur="€200–350/night",
                booking_url="https://www.booking.com/searchresults.html?ss=Funken+Lodge+Longyearbyen",
            ),
            HotelPick(
                name="Basecamp Hotel",
                tier="mid-range",
                area="Longyearbyen",
                why="Popular adventure-traveller base.",
                price_hint_eur="€150–250/night",
                booking_url="https://www.booking.com/searchresults.html?ss=Basecamp+Hotel+Longyearbyen",
            ),
        ],
        "booking": BookingGuide(
            difficulty="moderate",
            book_months_ahead=4,
            summary="Limited hotel beds in Longyearbyen; book flights and hotels together early for Feb–Mar aurora season.",
            step_by_step=[
                "1. Search London–Longyearbyen on SAS (often one ticket via OSL).",
                "2. Book hotels before they sell out — town has ~700 hotel rooms total.",
                "3. Register with Sysselmester if travelling outside town (polar bear country).",
            ],
            if_flights_full=[
                "Try Tromsø (TOS) → LYR on SAS/Norwegian instead of Oslo.",
                "Book package via Svalbard tour operators who hold room blocks.",
            ],
            contact=[{"name": "SAS", "url": "https://www.flysas.com", "phone": ""}],
        ),
    },
}

# Generic fallback for destinations without a profile
GENERIC_EUROPEAN = RouteOption(
    name="Direct or one-stop flight",
    rank=1,
    why_recommended="Search for non-stop first; one stop via a hub if cheaper.",
    total_travel_time="Varies",
    typical_cost_eur="Compare on Google Flights",
    reliability="Varies",
    legs=[
        FlightLeg(
            route="{origin} → {dest}",
            airlines=["Check Google Flights for carriers on your date"],
            duration="—",
            frequency="—",
            difficulty="easy",
            booking_url="https://www.google.com/travel/flights?q=flights+from+{origin}+to+{dest}",
        ),
    ],
)


def _resolve_profile(destination: str) -> dict[str, Any] | None:
    key = destination.lower()
    # Exact-ish match first
    for profile_key, profile in PROFILES.items():
        if profile_key in key:
            p = dict(profile)
            if inherit := p.pop("inherits", None):
                base = PROFILES.get(inherit, {})
                for k, v in base.items():
                    if k not in p or p[k] is None:
                        p[k] = v
            return p
    return None


def get_recommendations(origin: str, destination: str) -> dict[str, Any]:
    profile = _resolve_profile(destination)
    if not profile:
        route = GENERIC_EUROPEAN
        route.legs[0].route = route.legs[0].route.format(origin=origin, dest=destination)
        route.legs[0].booking_url = route.legs[0].booking_url.format(
            origin=quote_plus(origin), dest=quote_plus(destination)
        )
        return {
            "display_name": destination,
            "routes": [route],
            "hotels": _generic_hotels(destination),
            "booking": BookingGuide(
                difficulty="moderate",
                book_months_ahead=2,
                summary="Search Google Flights and book 6–8 weeks ahead for best fares.",
                step_by_step=[
                    "1. Compare Google Flights, Skyscanner, and Kayak.",
                    "2. Book accommodation with free cancellation until flights confirmed.",
                    "3. Check Rome2Rio if trains or ferries might be an option.",
                ],
                if_flights_full=[
                    "Try nearby airports or ±2 days date shift.",
                    "Set price alerts on Google Flights.",
                    "Check budget airlines from secondary airports.",
                ],
                contact=[],
            ),
        }

    routes = profile.get("routes_from_europe") or []
    from src.planner.origin_routes import adapt_routes
    routes = adapt_routes(routes, origin)
    return {
        "display_name": profile.get("display_name", destination),
        "routes": sorted(routes, key=lambda r: r.rank),
        "hotels": profile.get("hotels") or [],
        "booking": profile.get("booking"),
    }


def _generic_hotels(destination: str) -> list[HotelPick]:
    q = quote_plus(destination)
    return [
        HotelPick(
            name="Search top-rated hotels",
            tier="mid-range",
            area=destination,
            why="Sort Booking.com by review score and location for your dates.",
            price_hint_eur="Varies",
            booking_url=f"https://www.booking.com/searchresults.html?ss={q}",
        ),
    ]
