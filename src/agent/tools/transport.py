"""Transport search: flights, trains, ferries."""

from __future__ import annotations

import asyncio
from typing import Any

from src.config import settings
from src.providers import amadeus, geography


# Curated inter-city rail/ferry routes when live APIs aren't available
STATIC_ROUTES: list[dict[str, Any]] = [
  {
    "mode": "train",
    "from": "London",
    "to": "Paris",
    "operator": "Eurostar",
    "duration_hours": 2.5,
    "typical_price_eur": 89,
    "notes": "Book early for best fares; youth/rail pass discounts may apply",
  },
  {
    "mode": "ferry",
    "from": "Copenhagen",
    "to": "Nuuk (via Reykjavik/SFJ)",
    "operator": "No direct ferry — fly via Kangerlussuaq or Copenhagen–Nuuk",
    "duration_hours": 0,
    "typical_price_eur": 0,
    "notes": "Greenland is air-linked; Arctic Umiaq Line serves coastal towns only",
  },
  {
    "mode": "ferry",
    "from": "Hirtshals, Denmark",
    "to": "Tórshavn, Faroe Islands",
    "operator": "Smyril Line",
    "duration_hours": 38,
    "typical_price_eur": 120,
    "notes": "Seasonal; cabin supplements extra",
  },
  {
    "mode": "ferry",
    "from": "Ilulissat",
    "to": "Qeqertarsuaq",
    "operator": "Disko Line",
    "duration_hours": 3,
    "typical_price_eur": 45,
    "notes": "Summer schedule; whale watching en route",
  },
  {
    "mode": "train",
    "from": "Oslo",
    "to": "Bergen",
    "operator": "Vy (Bergensbanen)",
    "duration_hours": 7,
    "typical_price_eur": 35,
    "notes": "One of Europe's most scenic rail journeys",
  },
]


async def search_flights(
    origin: str,
    destination: str,
    departure_date: str,
    return_date: str | None = None,
    adults: int = 1,
) -> dict[str, Any]:
    """Search flight offers and prices."""
    origin_code = _resolve_iata(origin) or origin
    dest_code = _resolve_iata(destination)

    if not dest_code:
        geo = await geography.geocode(destination)
        hubs = geography.get_remote_hubs(destination)
        if hubs:
            dest_code = hubs[0].get("code") or None
        if not dest_code and geo:
            nearby = await geography.find_nearby_transport(geo["lat"], geo["lon"], radius_km=80)
            for hub in nearby:
                if hub.get("iata"):
                    dest_code = hub["iata"]
                    break

    if not dest_code:
        return {
            "status": "needs_clarification",
            "message": f"Could not resolve airport code for '{destination}'. Try a nearby city or airport name.",
            "suggestion": geography.get_remote_hubs(destination),
        }

    offers = await asyncio.to_thread(
        amadeus.search_flights,
        origin_code,
        dest_code,
        departure_date,
        return_date,
        adults,
    )

    if not offers and not amadeus.is_configured():
        return {
            "status": "demo",
            "message": "Amadeus API not configured — showing indicative routing.",
            "origin": origin_code,
            "destination": dest_code,
            "departure_date": departure_date,
            "return_date": return_date,
            "indicative_routes": _demo_flight_route(origin_code, dest_code),
            "setup_hint": "Add AMADEUS_CLIENT_ID and AMADEUS_CLIENT_SECRET to .env for live prices.",
        }

    return {
        "status": "ok",
        "origin": origin_code,
        "destination": dest_code,
        "departure_date": departure_date,
        "return_date": return_date,
        "offer_count": len(offers),
        "offers": offers,
        "cheapest": min(offers, key=lambda o: float(o.get("price_total") or 999999)) if offers else None,
    }


async def search_ground_transport(origin: str, destination: str) -> dict[str, Any]:
    """Find train, bus, and ferry options between two places."""
    origin_geo = await geography.geocode(origin)
    dest_geo = await geography.geocode(destination)

    static = [
        r for r in STATIC_ROUTES
        if _fuzzy_match(origin, r["from"]) and _fuzzy_match(destination, r["to"])
        or _fuzzy_match(origin, r["to"]) and _fuzzy_match(destination, r["from"])
    ]

    nearby_origin = []
    nearby_dest = []
    if origin_geo:
        nearby_origin = await geography.find_nearby_transport(origin_geo["lat"], origin_geo["lon"])
    if dest_geo:
        nearby_dest = await geography.find_nearby_transport(dest_geo["lat"], dest_geo["lon"])

    return {
        "origin": origin,
        "destination": destination,
        "known_routes": static,
        "transport_hubs_near_origin": nearby_origin[:8],
        "transport_hubs_near_destination": nearby_dest[:8],
        "tips": _ground_tips(origin, destination),
    }


def _resolve_iata(place: str) -> str | None:
    cleaned = place.strip().upper()
    if len(cleaned) == 3 and cleaned.isalpha():
        return cleaned
    return amadeus.resolve_city_code(place)


def _fuzzy_match(a: str, b: str) -> bool:
    return a.lower() in b.lower() or b.lower() in a.lower()


def _demo_flight_route(origin: str, dest: str) -> list[dict[str, Any]]:
    return [
        {
            "type": "likely_connection",
            "segments": [
                {"from": origin, "to": "hub (e.g. CPH/KEF)", "note": "International gateway"},
                {"from": "hub", "to": dest, "note": "Regional carrier (e.g. Air Greenland)"},
            ],
            "estimated_price_eur": "400–1200 depending on season",
        }
    ]


def _ground_tips(origin: str, destination: str) -> list[str]:
    tips = []
    combined = f"{origin} {destination}".lower()
    if "greenland" in combined or any(c in combined for c in ("nuuk", "ilulissat", "kangerlussuaq")):
        tips.extend([
            "International flights typically land at Kangerlussuaq (SFJ) or Nuuk (GOH) via Copenhagen or Reykjavik.",
            "Domestic Air Greenland flights connect settlements — book early, luggage limits apply.",
            "Coastal ferries (Arctic Umiaq Line) link west-coast towns in summer.",
            "Helicopter transfers serve settlements without runways.",
        ])
    if "svalbard" in combined or "longyearbyen" in combined:
        tips.append("Fly Oslo or Tromsø to Longyearbyen (LYR); no road network beyond town.")
    return tips
