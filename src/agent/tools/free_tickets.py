"""Check free tickets, rail passes, and zero-cost transport options."""

from __future__ import annotations

from typing import Any


# Programs that offer free or included transport
FREE_TRANSPORT_PROGRAMS: list[dict[str, Any]] = [
    {
        "program": "Interrail / Eurail",
        "regions": ["europe", "eu", "schengen"],
        "benefit": "Pass holders get flexible train travel; some ferries discounted",
        "free_days": "Depends on pass type (e.g. 4 travel days in 1 month)",
        "check_url": "https://www.interrail.eu",
    },
    {
        "program": "Swiss Travel Pass",
        "regions": ["switzerland", "ch"],
        "benefit": "Unlimited trains, buses, boats; free museum entry",
        "free_days": "Continuous or flex days per pass duration",
        "check_url": "https://www.swisspass.ch",
    },
    {
        "program": "Japan Rail Pass",
        "regions": ["japan", "jp"],
        "benefit": "Unlimited JR trains including some shinkansen",
        "free_days": "7, 14, or 21 consecutive days",
        "check_url": "https://japanrailpass.net",
    },
    {
        "program": "Air Greenland youth / resident fares",
        "regions": ["greenland", "gl"],
        "benefit": "Reduced domestic fares for residents; occasional promo seats",
        "free_days": "Not free — check Visit Greenland for package deals",
        "check_url": "https://visitgreenland.com",
    },
    {
        "program": "Free public transport cities",
        "regions": ["luxembourg", "tallinn", "melbourne cbd tram zone"],
        "benefit": "Zero-fare public transport for residents/visitors",
        "free_days": "Always (where applicable)",
        "check_url": "",
    },
    {
        "program": "Frequent flyer award seats",
        "regions": ["global"],
        "benefit": "Miles/points redemption — effectively 'free' flights plus taxes",
        "free_days": "Award availability varies by route and date",
        "check_url": "Check your airline loyalty program",
    },
    {
        "program": "Scandinavian rail pass",
        "regions": ["norway", "sweden", "denmark", "finland"],
        "benefit": "Multi-country train travel at fixed price",
        "free_days": "Flex or consecutive days",
        "check_url": "https://www.scandinavianrail.com",
    },
]


async def check_free_transport_options(
    origin: str,
    destination: str,
    travel_date: str | None = None,
    has_rail_pass: str | None = None,
) -> dict[str, Any]:
    """
    Check whether free/discounted transport applies for a route.
    Covers rail passes, city free transit, award seats, and seasonal promos.
    """
    combined = f"{origin} {destination}".lower()
    matching = []

    for prog in FREE_TRANSPORT_PROGRAMS:
        if any(r in combined for r in prog["regions"]) or prog["regions"] == ["global"]:
            matching.append(prog)

    if has_rail_pass:
        matching = [m for m in matching if has_rail_pass.lower() in m["program"].lower()] or matching

    tips = []
    if "greenland" in combined:
        tips.append(
            "Greenland has no free inter-settlement transport; domestic flights are subsidized for residents only."
        )
        tips.append("Look for Air Greenland 'Smart' fares and package deals via Visit Greenland.")
    if "flight" in combined or _is_long_haul(combined):
        tips.append(
            "Check award seat calendars (e.g. Virgin Flying Club, Aeroplan) 330 days out for 'free' mileage tickets."
        )
    if any(x in combined for x in ("train", "europe", "paris", "berlin", "rome")):
        tips.append("Compare point-to-point tickets vs. rail pass — passes win for multi-country loops.")

    return {
        "origin": origin,
        "destination": destination,
        "travel_date": travel_date,
        "applicable_programs": matching,
        "recommendations": tips,
        "note": "Live award-seat and promo availability requires airline/rail account login — this tool surfaces eligible programs.",
    }


def _is_long_haul(text: str) -> bool:
    long_haul_markers = ("usa", "australia", "asia", "south america", "africa", "antarctica")
    return any(m in text for m in long_haul_markers)
