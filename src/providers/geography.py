"""Geocoding and OpenStreetMap data for remote routing."""

from __future__ import annotations

from typing import Any

import httpx

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"

# Known remote destination hubs — airports, ferry ports, heliports
REMOTE_HUBS: dict[str, list[dict[str, str]]] = {
    "greenland": [
        {"name": "Nuuk (GOH)", "type": "airport", "code": "GOH", "hub_for": "capital & south"},
        {"name": "Kangerlussuaq (SFJ)", "type": "airport", "code": "SFJ", "hub_for": "international gateway"},
        {"name": "Ilulissat (JAV)", "type": "airport", "code": "JAV", "hub_for": "Disko Bay / icebergs"},
        {"name": "Sisimiut (JHS)", "type": "airport", "code": "JHS", "hub_for": "Arctic Circle Trail start"},
        {"name": "Narsarsuaq (UAK)", "type": "airport", "code": "UAK", "hub_for": "south Greenland"},
        {"name": "Air Greenland domestic network", "type": "airline", "code": "GL", "hub_for": "inter-settlement flights"},
        {"name": "Arctic Umiaq Line ferries", "type": "ferry", "code": "", "hub_for": "west coast coastal towns"},
        {"name": "Disko Line", "type": "ferry", "code": "", "hub_for": "Ilulissat ↔ Qeqertarsuaq"},
    ],
    "svalbard": [
        {"name": "Longyearbyen (LYR)", "type": "airport", "code": "LYR", "hub_for": "only commercial airport"},
        {"name": "SAS / Norwegian from Oslo/Tromsø", "type": "airline", "code": "", "hub_for": "international access"},
    ],
    "faroe islands": [
        {"name": "Vágar (FAE)", "type": "airport", "code": "FAE", "hub_for": "main airport"},
        {"name": "Smyril Line ferry", "type": "ferry", "code": "", "hub_for": "Denmark ↔ Faroes ↔ Iceland"},
    ],
    "iceland highlands": [
        {"name": "Reykjavík (KEF)", "type": "airport", "code": "KEF", "hub_for": "international gateway"},
        {"name": "Highland bus (4x4)", "type": "bus", "code": "", "hub_for": "Landmannalaugar, Þórsmörk (seasonal)"},
        {"name": "Domestic flights", "type": "airline", "code": "", "hub_for": "Akureyri, Egilsstaðir hubs"},
    ],
    "patagonia": [
        {"name": "El Calafate (FTE)", "type": "airport", "code": "FTE", "hub_for": "Perito Moreno glacier"},
        {"name": "Punta Arenas (PUQ)", "type": "airport", "code": "PUQ", "hub_for": "Torres del Paine access"},
        {"name": "Navimag / Australis cruises", "type": "ferry", "code": "", "hub_for": "Chilean fjords"},
    ],
    "bhutan": [
        {"name": "Paro (PBH)", "type": "airport", "code": "PBH", "hub_for": "only international airport"},
        {"name": "Drukair / Bhutan Airlines", "type": "airline", "code": "", "hub_for": "mandatory national carriers"},
    ],
    "easter island": [
        {"name": "Mataveri (IPC)", "type": "airport", "code": "IPC", "hub_for": "LATAM from Santiago"},
    ],
}


async def geocode(place: str) -> dict[str, Any] | None:
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.get(
            NOMINATIM_URL,
            params={"q": place, "format": "json", "limit": 1},
            headers={"User-Agent": "TripPlannerBot/1.0"},
        )
        resp.raise_for_status()
        data = resp.json()
        if not data:
            return None
        item = data[0]
        return {
            "name": item.get("display_name"),
            "lat": float(item["lat"]),
            "lon": float(item["lon"]),
            "type": item.get("type"),
            "country": item.get("address", {}).get("country") if isinstance(item.get("address"), dict) else None,
        }


async def find_nearby_transport(lat: float, lon: float, radius_km: int = 50) -> list[dict[str, Any]]:
    """Find airports, ferry terminals, train stations near coordinates via Overpass."""
    radius_m = radius_km * 1000
    query = f"""
    [out:json][timeout:25];
    (
      node["aeroway"="aerodrome"](around:{radius_m},{lat},{lon});
      node["aeroway"="terminal"](around:{radius_m},{lat},{lon});
      node["amenity"="ferry_terminal"](around:{radius_m},{lat},{lon});
      node["railway"="station"](around:{radius_m},{lat},{lon});
      node["aeroway"="heliport"](around:{radius_m},{lat},{lon});
    );
    out body 20;
    """
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            resp = await client.post(
                OVERPASS_URL,
                content=query,
                headers={"User-Agent": "TripPlannerBot/1.0", "Content-Type": "text/plain"},
            )
            resp.raise_for_status()
            elements = resp.json().get("elements", [])
        except Exception:
            return []

    results = []
    for el in elements:
        tags = el.get("tags", {})
        kind = "unknown"
        if tags.get("aeroway") == "aerodrome":
            kind = "airport"
        elif tags.get("aeroway") == "heliport":
            kind = "heliport"
        elif tags.get("amenity") == "ferry_terminal":
            kind = "ferry_terminal"
        elif tags.get("railway") == "station":
            kind = "train_station"
        results.append(
            {
                "name": tags.get("name", "Unnamed"),
                "type": kind,
                "iata": tags.get("iata") or tags.get("ref"),
                "operator": tags.get("operator"),
                "lat": el.get("lat"),
                "lon": el.get("lon"),
            }
        )
    return results


def get_remote_hubs(destination: str) -> list[dict[str, str]]:
    key = destination.lower().strip()
    for region, hubs in REMOTE_HUBS.items():
        if region in key or key in region:
            return hubs
    return []
