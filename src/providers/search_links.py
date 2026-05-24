"""Direct booking-site search URLs — no API key required."""

from __future__ import annotations

from urllib.parse import quote_plus


def google_flights(origin: str, destination: str, depart: str, return_date: str | None = None) -> str:
    q = f"flights from {origin} to {destination} on {depart}"
    if return_date:
        q += f" return {return_date}"
    return f"https://www.google.com/travel/flights?q={quote_plus(q)}"


def skyscanner(origin: str, destination: str, depart: str, return_date: str | None = None) -> str:
    path = (
        f"https://www.skyscanner.net/transport/flights/"
        f"{quote_plus(origin.lower())}/{quote_plus(destination.lower())}/{depart.replace('-', '')}/"
    )
    if return_date:
        path += f"{return_date.replace('-', '')}/"
    return path


def kayak_flights(origin: str, destination: str, depart: str, return_date: str | None = None) -> str:
    if return_date:
        return f"https://www.kayak.com/flights/{quote_plus(origin)}-{quote_plus(destination)}/{depart}/{return_date}"
    return f"https://www.kayak.com/flights/{quote_plus(origin)}-{quote_plus(destination)}/{depart}"


def booking_com(destination: str, check_in: str, check_out: str, guests: int = 1) -> str:
    return (
        "https://www.booking.com/searchresults.html"
        f"?ss={quote_plus(destination)}&checkin={check_in}&checkout={check_out}&group_adults={guests}"
    )


def hotels_com(destination: str, check_in: str, check_out: str) -> str:
    return (
        "https://www.hotels.com/Hotel-Search"
        f"?destination={quote_plus(destination)}&startDate={check_in}&endDate={check_out}"
    )


def rome2rio(origin: str, destination: str) -> str:
    return f"https://www.rome2rio.com/map/{quote_plus(origin)}/{quote_plus(destination)}"


def google_maps_places(destination: str, query: str = "things to do") -> str:
    return f"https://www.google.com/maps/search/{quote_plus(query + ' ' + destination)}"


def trainline(origin: str, destination: str, date: str) -> str:
    return f"https://www.thetrainline.com/search/{quote_plus(origin)}/{quote_plus(destination)}/{date}"


def build_all_links(
    origin: str,
    destination: str,
    depart: str,
    return_date: str | None,
    check_in: str,
    check_out: str,
) -> dict[str, str]:
    return {
        "Google Flights": google_flights(origin, destination, depart, return_date),
        "Skyscanner": skyscanner(origin, destination, depart, return_date),
        "Kayak": kayak_flights(origin, destination, depart, return_date),
        "Booking.com": booking_com(destination, check_in, check_out),
        "Hotels.com": hotels_com(destination, check_in, check_out),
        "Rome2Rio (trains/ferries/buses)": rome2rio(origin, destination),
        "Google Maps (things to do)": google_maps_places(destination),
    }
