"""Amadeus API client for flights and hotels."""

from __future__ import annotations

from datetime import date
from typing import Any

from src.config import settings

_client: Any = None


def _get_client():
    global _client
    if _client is not None:
        return _client
    if not settings.amadeus_client_id or not settings.amadeus_client_secret:
        return None
    try:
        from amadeus import Client, ResponseError

        _client = Client(
            client_id=settings.amadeus_client_id,
            client_secret=settings.amadeus_client_secret,
            hostname=settings.amadeus_hostname,
        )
        return _client
    except Exception:
        return None


def is_configured() -> bool:
    return bool(settings.amadeus_client_id and settings.amadeus_client_secret)


def search_flights(
    origin: str,
    destination: str,
    departure_date: str,
    return_date: str | None = None,
    adults: int = 1,
    max_results: int = 10,
) -> list[dict[str, Any]]:
    client = _get_client()
    if not client:
        return []

    params: dict[str, Any] = {
        "originLocationCode": origin.upper()[:3],
        "destinationLocationCode": destination.upper()[:3],
        "departureDate": departure_date,
        "adults": adults,
        "max": max_results,
        "currencyCode": "EUR",
    }
    if return_date:
        params["returnDate"] = return_date

    try:
        response = client.shopping.flight_offers_search.get(**params)
    except Exception:
        return []

    offers = []
    for offer in response.data or []:
        itineraries = offer.get("itineraries", [])
        price = offer.get("price", {})
        segments_summary = []
        for itin in itineraries:
            for seg in itin.get("segments", []):
                dep = seg.get("departure", {})
                arr = seg.get("arrival", {})
                segments_summary.append(
                    {
                        "from": dep.get("iataCode"),
                        "to": arr.get("iataCode"),
                        "departure": dep.get("at"),
                        "arrival": arr.get("at"),
                        "carrier": seg.get("carrierCode"),
                        "flight_number": seg.get("number"),
                        "duration": seg.get("duration"),
                    }
                )
        offers.append(
            {
                "id": offer.get("id"),
                "price_total": price.get("total"),
                "currency": price.get("currency"),
                "seats_available": offer.get("numberOfBookableSeats"),
                "one_way": len(itineraries) == 1,
                "segments": segments_summary,
                "booking_class": offer.get("travelerPricings", [{}])[0]
                .get("fareDetailsBySegment", [{}])[0]
                .get("cabin"),
            }
        )
    return offers


def search_hotels_by_city(
    city_code: str,
    check_in: str,
    check_out: str,
    adults: int = 1,
    max_results: int = 10,
) -> list[dict[str, Any]]:
    client = _get_client()
    if not client:
        return []

    try:
        hotel_list = client.reference_data.locations.hotels.by_city.get(
            cityCode=city_code.upper()[:3]
        )
    except Exception:
        return []

    hotel_ids = [h["hotelId"] for h in (hotel_list.data or [])[:20]]
    if not hotel_ids:
        return []

    try:
        offers_resp = client.shopping.hotel_offers_search.get(
            hotelIds=",".join(hotel_ids[:10]),
            checkInDate=check_in,
            checkOutDate=check_out,
            adults=adults,
        )
    except Exception:
        return []

    hotels = []
    for item in offers_resp.data or []:
        hotel = item.get("hotel", {})
        best_offer = (item.get("offers") or [{}])[0]
        price = best_offer.get("price", {})
        hotels.append(
            {
                "hotel_id": hotel.get("hotelId"),
                "name": hotel.get("name"),
                "chain": hotel.get("chainCode"),
                "price_total": price.get("total"),
                "currency": price.get("currency"),
                "check_in": check_in,
                "check_out": check_out,
                "room_type": best_offer.get("room", {}).get("typeEstimated", {}).get("category"),
            }
        )

    hotels.sort(key=lambda h: float(h.get("price_total") or 999999))
    return hotels[:max_results]


def resolve_city_code(query: str) -> str | None:
    """Resolve city name to IATA city code via Amadeus."""
    client = _get_client()
    if not client:
        return None
    try:
        resp = client.reference_data.locations.get(
            keyword=query,
            subType="CITY,AIRPORT",
            page={"limit": 5},
        )
        for loc in resp.data or []:
            code = loc.get("iataCode")
            if code:
                return code
    except Exception:
        pass
    return None
