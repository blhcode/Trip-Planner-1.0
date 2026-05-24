"""Multi-modal journey planning for remote and complex destinations."""

from __future__ import annotations

from typing import Any

from src.config import settings
from src.providers import geography


async def plan_journey_to_remote_place(
    origin: str,
    destination: str,
    departure_date: str,
    return_date: str | None = None,
    flexibility: str = "moderate",
) -> dict[str, Any]:
    """
    Build a step-by-step itinerary to reach even very remote destinations
    (e.g. Greenland settlements, Svalbard, Patagonia lodges).
    """
    dest_geo = None
    try:
        dest_geo = await geography.geocode(destination)
    except Exception:
        pass
    remote_hubs = geography.get_remote_hubs(destination)
    nearby = []
    if dest_geo:
        nearby = await geography.find_nearby_transport(
            dest_geo["lat"], dest_geo["lon"], radius_km=100
        )

    origin_iata = _resolve_iata(origin) or origin
    gateway = _pick_gateway(destination, remote_hubs, nearby)

    legs: list[dict[str, Any]] = []

    # Leg 1: Home to international gateway
    if gateway.get("international_hub"):
        legs.append(
            {
                "step": 1,
                "description": f"Fly {origin} → {gateway['international_hub']['name']}",
                "mode": "flight",
                "from": origin_iata,
                "to": gateway["international_hub"].get("code"),
                "notes": gateway["international_hub"].get("notes", ""),
            }
        )

    # Leg 2: Gateway to regional hub (if needed)
    if gateway.get("regional_hub"):
        rh = gateway["regional_hub"]
        legs.append(
            {
                "step": len(legs) + 1,
                "description": f"{rh.get('mode', 'Fly')} to {rh['name']}",
                "mode": rh.get("mode", "flight"),
                "operator": rh.get("operator"),
                "notes": rh.get("notes", ""),
            }
        )

    # Leg 3: Last mile
    if gateway.get("last_mile"):
        lm = gateway["last_mile"]
        legs.append(
            {
                "step": len(legs) + 1,
                "description": lm["description"],
                "mode": lm.get("mode"),
                "operator": lm.get("operator"),
                "notes": lm.get("notes", ""),
            }
        )

    if not legs:
        legs = [
            {
                "step": 1,
                "description": f"Search flights {origin} → nearest airport to {destination}",
                "mode": "flight",
                "notes": "Use search_flights tool with resolved airport codes.",
            }
        ]

    warnings = _remote_warnings(destination)
    season = _season_advice(destination, departure_date)

    return {
        "origin": origin,
        "destination": destination,
        "departure_date": departure_date,
        "return_date": return_date,
        "flexibility": flexibility,
        "coordinates": dest_geo,
        "known_hubs": remote_hubs,
        "nearby_transport": nearby[:10],
        "recommended_legs": legs,
        "estimated_total_travel_hours": _estimate_hours(legs),
        "warnings": warnings,
        "season_advice": season,
        "booking_order": [
            "Book international flights first (longest lead time)",
            "Reserve domestic/regional connections (often limited frequency)",
            "Arrange last-mile boat/helicopter with local operator",
            "Book accommodation — remote areas have limited capacity",
        ],
    }


def _resolve_iata(place: str) -> str | None:
    cleaned = place.strip().upper()
    if len(cleaned) == 3 and cleaned.isalpha():
        return cleaned
    return None


def _pick_gateway(
    destination: str,
    remote_hubs: list[dict[str, str]],
    nearby: list[dict[str, Any]],
) -> dict[str, Any]:
    key = destination.lower()

    if "greenland" in key or any(x in key for x in ("nuuk", "ilulissat", "sisimiut", "kangerlussuaq")):
        return {
            "international_hub": {
                "name": "Copenhagen (CPH) or Reykjavik (KEF)",
                "code": "CPH",
                "notes": "Most European/N American routes connect via CPH (Air Greenland) or KEF (Icelandair/Norse Atlantic)",
            },
            "regional_hub": {
                "name": "Kangerlussuaq (SFJ) or Nuuk (GOH)",
                "mode": "flight",
                "operator": "Air Greenland",
                "notes": "SFJ is the main international runway; domestic network radiates from here",
            },
            "last_mile": _greenland_last_mile(key),
        }

    if "svalbard" in key or "longyearbyen" in key:
        return {
            "international_hub": {"name": "Oslo (OSL)", "code": "OSL", "notes": "SAS daily in season"},
            "regional_hub": {
                "name": "Longyearbyen (LYR)",
                "mode": "flight",
                "operator": "SAS",
                "notes": "2–3 hours/travelers; rifle required outside town (polar bears)",
            },
        }

    if "faroe" in key:
        return {
            "international_hub": {"name": "Copenhagen (CPH)", "code": "CPH", "notes": ""},
            "regional_hub": {
                "name": "Vágar (FAE)",
                "mode": "flight",
                "operator": "Atlantic Airways",
                "notes": "Or Smyril Line ferry from Hirtshals (~38 h)",
            },
        }

    # Generic: use nearest airport from OSM
    airports = [n for n in nearby if n.get("type") == "airport" and n.get("iata")]
    if airports:
        ap = airports[0]
        return {
            "international_hub": None,
            "regional_hub": {
                "name": ap["name"],
                "mode": "flight",
                "operator": ap.get("operator"),
                "notes": f"IATA: {ap.get('iata')}",
            },
        }

    if remote_hubs:
        air = next((h for h in remote_hubs if h.get("type") == "airport"), remote_hubs[0])
        return {"regional_hub": {"name": air["name"], "mode": "flight", "notes": air.get("hub_for", "")}}

    return {}


def _greenland_last_mile(key: str) -> dict[str, str] | None:
    if "ilulissat" in key:
        return {
            "description": "Domestic flight CPH/SFJ hub → Ilulissat (JAV) or helicopter to Eqi lodge",
            "mode": "flight/helicopter",
            "operator": "Air Greenland / local boat operators",
            "notes": "Disko Line ferry to Qeqertarsuaq in summer",
        }
    if "eqi" in key or "glacier" in key:
        return {
            "description": "Boat transfer Ilulissat → Eqi Glacier Camp (World of Greenland)",
            "mode": "boat",
            "operator": "World of Greenland",
            "notes": "Overnight at glacier camp; book as package",
        }
    if "sisimiut" in key:
        return {
            "description": "Domestic flight to JHS; Arctic Circle Trail ends (hike to Kangerlussuaq)",
            "mode": "flight + hike",
            "operator": "Air Greenland",
            "notes": "Trail is 160 km, 7–10 days, July–August only",
        }
    return {
        "description": "Domestic Air Greenland or coastal ferry to final settlement",
        "mode": "flight/ferry",
        "operator": "Air Greenland / Arctic Umiaq Line",
        "notes": "Schedules vary seasonally — verify before booking accommodation",
    }


def _remote_warnings(destination: str) -> list[str]:
    key = destination.lower()
    base = [
        "Remote travel can be disrupted by weather — build buffer days.",
        "Some routes operate seasonally only (check operator calendars).",
    ]
    if "greenland" in key:
        base.extend([
            "Domestic flights have strict baggage weight limits (often 20 kg).",
            "No roads between towns — all inter-town travel is air, sea, or foot in summer.",
        ])
    return base


def _season_advice(destination: str, departure_date: str) -> str:
    key = destination.lower()
    month = int(departure_date.split("-")[1]) if departure_date and "-" in departure_date else 0
    if "greenland" in key:
        if month in (6, 7, 8):
            return "Summer: midnight sun, hiking, boat tours; peak season — book early."
        if month in (12, 1, 2):
            return "Winter: northern lights, dog sledding; limited daylight and some routes suspended."
        return "Shoulder season: fewer tourists but some activities/operators limited."
    return "Verify local season for your activities (hiking, wildlife, etc.)."


def _estimate_hours(legs: list[dict[str, Any]]) -> str:
    # Rough heuristic for planning
    hours = len(legs) * 4 + max(0, len(legs) - 1) * 2
    return f"~{hours}–{hours + 8} hours total travel time (excluding layovers overnight)"
