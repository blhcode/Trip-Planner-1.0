"""Points of interest and activities."""

from __future__ import annotations

from typing import Any

from src.providers import attractions, geography


async def find_places_of_interest(
    destination: str,
    interests: str | None = None,
    radius_km: int = 15,
) -> dict[str, Any]:
    """Find tourist attractions, nature, culture near a destination."""
    kinds = "interesting_places,cultural,historic,natural,beaches,museums,architecture"
    if interests:
        interest_map = {
            "hiking": "natural,mountain,trail",
            "food": "foods,cafes,restaurants",
            "history": "historic,archaeological,museums",
            "wildlife": "natural,zoos,aquariums",
            "beach": "beaches",
            "art": "cultural,museums,galleries",
            "nightlife": "nightclubs,bars",
        }
        for keyword, mapped in interest_map.items():
            if keyword in interests.lower():
                kinds = mapped
                break

    places = await attractions.search_attractions(
        destination,
        radius_m=radius_km * 1000,
        kinds=kinds,
    )

    remote_hubs = geography.get_remote_hubs(destination)
    highlights = _curated_highlights(destination)

    return {
        "destination": destination,
        "interests_filter": interests,
        "place_count": len(places),
        "places": places,
        "curated_highlights": highlights,
        "remote_access_notes": remote_hubs if remote_hubs else None,
    }


def _curated_highlights(destination: str) -> list[dict[str, str]]:
    key = destination.lower()
    catalog: dict[str, list[dict[str, str]]] = {
        "greenland": [
            {"name": "Ilulissat Icefjord", "type": "UNESCO natural site", "note": "Boat tours to calving glaciers"},
            {"name": "Eqi Glacier", "type": "Expedition lodge", "note": "Boat from Ilulissat; overnight at glacier camp"},
            {"name": "Nuuk National Museum", "type": "Culture", "note": "Inuit history and mummies of Qilakitsoq"},
            {"name": "Arctic Circle Trail", "type": "Hiking", "note": "Sisimiut to Kangerlussuaq, ~160 km, summer only"},
            {"name": "Disko Island", "type": "Nature", "note": "Basalt columns, hot springs — ferry from Ilulissat"},
        ],
        "iceland": [
            {"name": "Golden Circle", "type": "Day trip", "note": "Þingvellir, Geysir, Gullfoss from Reykjavík"},
            {"name": "Landmannalaugar", "type": "Hiking", "note": "Highland bus in summer; rhyolite mountains"},
        ],
        "svalbard": [
            {"name": "Global Seed Vault exterior", "type": "Landmark", "note": "View from outside; guided town tours"},
            {"name": "Northern lights / midnight sun", "type": "Seasonal", "note": "Polar night vs. midnight sun seasons"},
        ],
    }
    for region, items in catalog.items():
        if region in key:
            return items
    return []
