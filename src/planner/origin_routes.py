"""Map departure cities to region-specific flight info for route adaptation."""

from __future__ import annotations

from dataclasses import replace
from urllib.parse import quote_plus

from src.planner.travel_guide import FlightLeg, RouteOption

OCEANIA = {
    "sydney", "melbourne", "brisbane", "perth", "adelaide", "canberra",
    "auckland", "wellington", "christchurch", "hobart", "darwin",
}
EUROPE = {
    "london", "paris", "berlin", "amsterdam", "dublin", "edinburgh", "manchester",
    "rome", "madrid", "barcelona", "oslo", "copenhagen", "stockholm", "helsinki",
    "brussels", "vienna", "zurich", "geneva", "frankfurt", "munich",
}
NORTH_AMERICA = {
    "new york", "nyc", "boston", "chicago", "los angeles", "la", "san francisco",
    "seattle", "toronto", "vancouver", "montreal", "washington", "miami", "denver",
}
ASIA = {
    "singapore", "tokyo", "hong kong", "bangkok", "dubai", "doha", "delhi", "mumbai",
    "beijing", "shanghai", "seoul", "kuala lumpur", "jakarta",
}

# First-leg templates: origin region → hub airport for Greenland/Europe remote routes
TO_CPH = {
    "oceania": FlightLeg(
        route="{origin} → Copenhagen (CPH)",
        airlines=["Qatar Airways", "Singapore Airlines", "Emirates", "Qantas"],
        duration="22–28 h (1 stop via DOH, SIN, or DXB)",
        frequency="Daily connections",
        difficulty="moderate",
        booking_url="https://www.google.com/travel/flights?q=flights+from+{origin_q}+to+Copenhagen",
        notes="No direct flights from Australia/NZ — connect via Doha, Singapore, or Dubai. Allow 3 h+ layover for Air Greenland.",
    ),
    "north_america": FlightLeg(
        route="{origin} → Copenhagen (CPH)",
        airlines=["SAS", "United", "Delta", "Lufthansa", "Icelandair"],
        duration="10–14 h (often 1 stop)",
        frequency="Multiple daily",
        difficulty="easy",
        booking_url="https://www.google.com/travel/flights?q=flights+from+{origin_q}+to+Copenhagen",
        notes="Direct or one-stop via Newark, Frankfurt, or Reykjavik.",
    ),
    "asia": FlightLeg(
        route="{origin} → Copenhagen (CPH)",
        airlines=["SAS", "Qatar Airways", "Emirates", "Turkish Airlines", "Thai Airways"],
        duration="14–20 h",
        frequency="Daily",
        difficulty="moderate",
        booking_url="https://www.google.com/travel/flights?q=flights+from+{origin_q}+to+Copenhagen",
        notes="Connect via European or Middle Eastern hub.",
    ),
    "europe": FlightLeg(
        route="{origin} → Copenhagen (CPH)",
        airlines=["SAS", "Norwegian", "easyJet", "Ryanair", "British Airways"],
        duration="1h 30m – 3h",
        frequency="Multiple daily",
        difficulty="easy",
        booking_url="https://www.google.com/travel/flights?q=flights+from+{origin_q}+to+Copenhagen",
        notes="Book 2–3 h minimum layover before Air Greenland connection.",
    ),
}

TO_KEF = {
    "oceania": FlightLeg(
        route="{origin} → Reykjavik (KEF)",
        airlines=["Qatar Airways", "Finnair", "Icelandair (via Europe)"],
        duration="24–30 h (2 stops typical)",
        frequency="Daily connections",
        difficulty="moderate",
        booking_url="https://www.google.com/travel/flights?q=flights+from+{origin_q}+to+Reykjavik",
        notes="Alternative to Copenhagen; check Air Greenland seasonal KEF routes.",
    ),
    "north_america": FlightLeg(
        route="{origin} → Reykjavik (KEF)",
        airlines=["Icelandair", "Delta", "United"],
        duration="6–10 h",
        frequency="Daily from east coast",
        difficulty="easy",
        booking_url="https://www.google.com/travel/flights?q=flights+from+{origin_q}+to+Reykjavik",
        notes="Icelandair flies direct from several US cities.",
    ),
    "europe": FlightLeg(
        route="{origin} → Reykjavik (KEF)",
        airlines=["Icelandair", "easyJet", "British Airways"],
        duration="3h",
        frequency="Multiple daily",
        difficulty="easy",
        booking_url="https://www.google.com/travel/flights?q=flights+from+{origin_q}+to+Reykjavik",
        notes="",
    ),
}

TO_LIS = {
    "oceania": FlightLeg(
        route="{origin} → Lisbon (LIS)",
        airlines=["Qatar Airways", "Emirates", "Singapore Airlines", "TAP (via Europe)"],
        duration="22–28 h (1–2 stops)",
        frequency="Daily connections",
        difficulty="moderate",
        booking_url="https://www.google.com/travel/flights?q=flights+from+{origin_q}+to+Lisbon",
        notes="Often via Doha, Dubai, or a European hub. TAP flies from Brazil too.",
    ),
    "europe": FlightLeg(
        route="{origin} → Lisbon (LIS)",
        airlines=["TAP Air Portugal", "British Airways", "easyJet", "Ryanair"],
        duration="2h 45m – 3h",
        frequency="15+ daily from London",
        difficulty="easy",
        booking_url="https://www.google.com/travel/flights?q=flights+from+{origin_q}+to+Lisbon",
        notes="",
    ),
}

TO_OSL = {
    "oceania": FlightLeg(
        route="{origin} → Oslo (OSL)",
        airlines=["Qatar Airways", "Emirates", "Singapore Airlines", "SAS"],
        duration="22–28 h",
        frequency="Daily connections",
        difficulty="moderate",
        booking_url="https://www.google.com/travel/flights?q=flights+from+{origin_q}+to+Oslo",
        notes="Gateway for Svalbard — connect via Doha, Dubai, or Singapore.",
    ),
    "europe": FlightLeg(
        route="{origin} → Oslo (OSL)",
        airlines=["SAS", "Norwegian", "British Airways"],
        duration="2h – 2h 30m",
        frequency="Multiple daily",
        difficulty="easy",
        booking_url="https://www.google.com/travel/flights?q=flights+from+{origin_q}+to+Oslo",
        notes="",
    ),
}


def region_for(origin: str) -> str:
    key = origin.lower().strip()
    if key in OCEANIA or "australia" in key or "new zealand" in key:
        return "oceania"
    if key in NORTH_AMERICA or "usa" in key or "canada" in key:
        return "north_america"
    if key in ASIA:
        return "asia"
    if key in EUROPE:
        return "europe"
    # Heuristic: common non-European English city names
    if any(x in key for x in ("sydney", "melbourne", "auckland", "brisbane", "perth")):
        return "oceania"
    if any(x in key for x in ("tokyo", "singapore", "dubai", "bangkok", "hong kong")):
        return "asia"
    if any(x in key for x in ("york", "chicago", "toronto", "vancouver", "angeles")):
        return "north_america"
    return "europe"  # default


def _fill_leg(template: FlightLeg, origin: str) -> FlightLeg:
    oq = quote_plus(origin)
    return FlightLeg(
        route=template.route.format(origin=origin, origin_q=oq),
        airlines=list(template.airlines),
        duration=template.duration,
        frequency=template.frequency,
        difficulty=template.difficulty,
        booking_url=template.booking_url.format(origin=origin, origin_q=oq),
        notes=template.notes.format(origin=origin, origin_q=oq) if "{origin" in template.notes else template.notes,
    )


def adapt_routes(routes: list[RouteOption], origin: str) -> list[RouteOption]:
    """Replace hardcoded London/Europe first legs with origin-appropriate flights."""
    if not routes:
        return routes

    reg = region_for(origin)
    origin_lower = origin.lower().strip()

    # Already a European hub city used in templates — light touch-up only
    if origin_lower in ("london", "copenhagen", "oslo", "reykjavik", "lisbon"):
        return _swap_london_text(routes, origin)

    adapted: list[RouteOption] = []
    for route in routes:
        new_legs = list(route.legs)
        if not new_legs:
            adapted.append(route)
            continue

        hub = _detect_hub(new_legs[0].route)
        template_map = {"CPH": TO_CPH, "KEF": TO_KEF, "LIS": TO_LIS, "OSL": TO_OSL}
        templates = template_map.get(hub, TO_CPH)

        if reg != "europe" or not _leg_mentions_london(new_legs[0]):
            if reg in templates:
                new_legs[0] = _fill_leg(templates[reg], origin)
            else:
                new_legs[0] = _fill_leg(TO_CPH.get(reg, TO_CPH["europe"]), origin)

        why = route.why_recommended
        if reg == "oceania":
            why = why.replace("London connections", f"connections from {origin}")
            why = why.replace("CPH has the most London connections", f"CPH is the main Air Greenland gateway — fly from {origin} via Asia or the Middle East")
        elif reg == "north_america":
            why = why.replace("London connections", f"connections from {origin}")

        cost = route.typical_cost_eur
        if reg == "oceania" and "€900" in cost:
            cost = "A$2,500–4,500 / €1,400–2,200 return"

        time = route.total_travel_time
        if reg == "oceania" and "12–16" in time:
            time = "28–36 h door-to-door (long-haul + Greenland legs)"

        adapted.append(
            RouteOption(
                name=route.name,
                rank=route.rank,
                legs=new_legs,
                total_travel_time=time,
                typical_cost_eur=cost,
                reliability=route.reliability,
                why_recommended=why,
                downsides=route.downsides,
            )
        )
    return adapted


def _detect_hub(route_text: str) -> str:
    upper = route_text.upper()
    if "CPH" in upper or "COPENHAGEN" in upper:
        return "CPH"
    if "KEF" in upper or "REYKJAVIK" in upper:
        return "KEF"
    if "LIS" in upper or "LISBON" in upper:
        return "LIS"
    if "OSL" in upper or "OSLO" in upper:
        return "OSL"
    return "CPH"


def _leg_mentions_london(leg: FlightLeg) -> bool:
    return "london" in leg.route.lower() or "lhr" in leg.route.lower()


def _swap_london_text(routes: list[RouteOption], origin: str) -> list[RouteOption]:
    """For European origins, replace London label with actual origin in leg text/URLs."""
    out = []
    oq = quote_plus(origin)
    for route in routes:
        legs = []
        for leg in route.legs:
            legs.append(
                FlightLeg(
                    route=leg.route.replace("London (LHR/LGW/STN)", origin).replace("London", origin),
                    airlines=leg.airlines,
                    duration=leg.duration,
                    frequency=leg.frequency,
                    difficulty=leg.difficulty,
                    booking_url=leg.booking_url.replace("London", oq).replace("london", oq),
                    notes=leg.notes,
                )
            )
        out.append(RouteOption(
            name=route.name, rank=route.rank, legs=legs,
            total_travel_time=route.total_travel_time,
            typical_cost_eur=route.typical_cost_eur,
            reliability=route.reliability,
            why_recommended=route.why_recommended.replace("London", origin),
            downsides=route.downsides,
        ))
    return out
