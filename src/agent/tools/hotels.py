"""Hotel search and accommodation options."""

from __future__ import annotations

import asyncio
from typing import Any

from src.providers import amadeus, geography


async def search_hotels(
    destination: str,
    check_in: str,
    check_out: str,
    adults: int = 1,
    budget_per_night_eur: float | None = None,
) -> dict[str, Any]:
    """Search hotels with prices for a destination."""
    city_code = amadeus.resolve_city_code(destination)

    if not city_code:
        geo = await geography.geocode(destination)
        hubs = geography.get_remote_hubs(destination)
        if hubs:
            for hub in hubs:
                if hub.get("code") and hub.get("type") == "airport":
                    city_code = hub["code"]
                    break

    if not city_code:
        return {
            "status": "needs_clarification",
            "message": f"Could not resolve city code for '{destination}'.",
            "alternatives": _accommodation_tips(destination),
        }

    hotels = await asyncio.to_thread(
        amadeus.search_hotels_by_city,
        city_code,
        check_in,
        check_out,
        adults,
    )

    if budget_per_night_eur and hotels:
        nights = max(_nights_between(check_in, check_out), 1)
        hotels = [
            h for h in hotels
            if h.get("price_total") and float(h["price_total"]) / nights <= budget_per_night_eur
        ]

    if not hotels and not amadeus.is_configured():
        return {
            "status": "demo",
            "destination": destination,
            "city_code": city_code,
            "check_in": check_in,
            "check_out": check_out,
            "message": "Amadeus not configured — accommodation guidance only.",
            "tips": _accommodation_tips(destination),
            "setup_hint": "Add AMADEUS credentials for live hotel prices.",
        }

    return {
        "status": "ok",
        "destination": destination,
        "city_code": city_code,
        "check_in": check_in,
        "check_out": check_out,
        "hotel_count": len(hotels),
        "hotels": hotels,
        "cheapest": hotels[0] if hotels else None,
    }


def _nights_between(check_in: str, check_out: str) -> int:
    from datetime import datetime
    try:
        d1 = datetime.strptime(check_in, "%Y-%m-%d")
        d2 = datetime.strptime(check_out, "%Y-%m-%d")
        return (d2 - d1).days
    except ValueError:
        return 1


def _accommodation_tips(destination: str) -> list[str]:
    key = destination.lower()
    tips = ["Book refundable rates when weather can disrupt travel (Arctic/remote areas)."]
    if "greenland" in key:
        tips.extend([
            "Nuuk and Ilulissat have hotels and guesthouses; smaller settlements use host homes or lodge packages.",
            "Arctic Hotel Ilulissat and Hotel Hans Egede (Nuuk) are common bases.",
            "Expedition lodges (e.g. Eqi Glacier) require boat/helicopter transfer — book as packages.",
        ])
    elif "svalbard" in key:
        tips.append("Longyearbyen has limited hotel stock — book months ahead for peak season.")
    return tips
