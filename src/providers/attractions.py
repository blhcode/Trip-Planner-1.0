"""OpenTripMap and Wikipedia for points of interest."""

from __future__ import annotations

from typing import Any

import httpx

OPENTRIPMAP_BASE = "https://api.opentripmap.com/0.1/en/places"


async def geocode_place(name: str) -> tuple[float, float] | None:
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.get(
            f"{OPENTRIPMAP_BASE}/geoname",
            params={"name": name, "apikey": "demo"},
        )
        if resp.status_code != 200:
            return None
        data = resp.json()
        if "lat" in data and "lon" in data:
            return float(data["lat"]), float(data["lon"])
    return None


async def search_attractions(
    place: str,
    radius_m: int = 10000,
    kinds: str = "interesting_places,cultural,historic,natural,beaches,museums",
    limit: int = 15,
) -> list[dict[str, Any]]:
    coords = await geocode_place(place)
    if not coords:
        return await _fallback_wikipedia(place, limit)

    lat, lon = coords
    params: dict[str, Any] = {
        "radius": radius_m,
        "lon": lon,
        "lat": lat,
        "kinds": kinds,
        "format": "json",
        "limit": limit,
        "apikey": "demo",
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.get(f"{OPENTRIPMAP_BASE}/radius", params=params)
        if resp.status_code != 200:
            return await _fallback_wikipedia(place, limit)
        features = resp.json().get("features", [])

    results = []
    for feat in features:
        props = feat.get("properties", {})
        results.append(
            {
                "name": props.get("name") or "Unnamed",
                "kinds": props.get("kinds", "").replace(",", ", "),
                "distance_m": round(props.get("dist", 0)),
                "rate": props.get("rate"),
                "wikidata": props.get("wikidata"),
                "osm": props.get("osm"),
            }
        )
    return results or await _fallback_wikipedia(place, limit)


async def _fallback_wikipedia(place: str, limit: int) -> list[dict[str, Any]]:
    """Free fallback using Wikipedia geosearch."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        geo_resp = await client.get(
            "https://en.wikipedia.org/w/api.php",
            params={
                "action": "query",
                "list": "geosearch",
                "gscoord": "0|0|100000",
                "gsradius": 50000,
                "gssearch": place,
                "format": "json",
            },
        )
        # Try direct search instead
        search_resp = await client.get(
            "https://en.wikipedia.org/w/api.php",
            params={
                "action": "query",
                "list": "search",
                "srsearch": f"tourist attractions {place}",
                "format": "json",
                "srlimit": limit,
            },
        )
        if search_resp.status_code != 200:
            return []
        items = search_resp.json().get("query", {}).get("search", [])

    return [
        {
            "name": item.get("title", "").replace(" ", " "),
            "kinds": "Wikipedia",
            "snippet": item.get("snippet", "").replace("<span class=\"searchmatch\">", "").replace("</span>", ""),
            "source": "wikipedia",
        }
        for item in items[:limit]
    ]
