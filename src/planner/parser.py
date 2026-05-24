"""Extract trip details from natural language — no AI required."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, timedelta

MONTHS = {
    "january": 1, "jan": 1, "february": 2, "feb": 2, "march": 3, "mar": 3,
    "april": 4, "apr": 4, "may": 5, "june": 6, "jun": 6, "july": 7, "jul": 7,
    "august": 8, "aug": 8, "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10, "november": 11, "nov": 11, "december": 12, "dec": 12,
}

SUGGESTION_PHRASES = (
    "suggest", "recommend", "recommendation", "ideas", "inspiration",
    "where should i go", "where to go", "where can i go",
    "places to holiday", "places to visit", "holiday destination",
    "holiday ideas", "trip ideas", "destination ideas",
    "best places", "somewhere to go", "where to travel",
)


@dataclass
class TripIntent:
    destination: str | None = None
    origin: str | None = None
    departure_date: str | None = None
    return_date: str | None = None
    nights: int | None = None
    budget_eur: float | None = None
    interests: str | None = None
    wants_flights: bool = True
    wants_hotels: bool = True
    wants_places: bool = True
    wants_transport: bool = True
    wants_remote_routing: bool = False
    wants_free_transport: bool = False
    wants_suggestions: bool = False
    raw_query: str = ""


def parse_query(text: str) -> TripIntent:
    q = text.strip()
    lower = q.lower()
    intent = TripIntent(raw_query=q)

    intent.wants_suggestions = any(p in lower for p in SUGGESTION_PHRASES)

    intent.wants_remote_routing = any(
        k in lower for k in ("remote", "how do i get", "how to get", "route to", "icefjord", "greenland", "svalbard")
    )
    intent.wants_free_transport = any(
        k in lower for k in ("free", "jr pass", "interrail", "eurail", "rail pass", "award")
    )
    intent.wants_flights = "flight" in lower or "fly" in lower or "trip" in lower or "plan" in lower
    intent.wants_hotels = "hotel" in lower or "accommodation" in lower or "stay" in lower or "trip" in lower or "plan" in lower
    intent.wants_places = any(k in lower for k in ("see", "visit", "attraction", "things to do", "places", "must-see", "interest"))
    intent.wants_transport = any(k in lower for k in ("train", "ferry", "boat", "bus", "ground", "transport"))

    # Origin: "from Sydney", "leaving Sydney", "Sydney to Greenland"
    origin_patterns = [
        r"\bfrom\s+([A-Za-z][A-Za-z\s,\-]{1,40}?)(?:\s+(?:to|in|for|on|during|\d)|$|,|\.)",
        r"\bleaving\s+([A-Za-z][A-Za-z\s,\-]{1,40}?)(?:\s+(?:to|for|on|\d)|$|,)",
        r"(?:^|\b)([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)?)\s+to\s+",
    ]
    for pat in origin_patterns:
        if m := re.search(pat, q, re.I):
            candidate = m.group(1).strip().rstrip(",.")
            if candidate.lower() not in ("a", "the", "my", "plan", "trip", "fly", "get", "suggest", "find"):
                intent.origin = candidate
                break

    # Destination — skip if this is a pure suggestion query
    if not intent.wants_suggestions or _has_explicit_destination(q, lower):
        dest_patterns = [
            r"\b(?:[A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)?\s+)?to\s+([A-Za-z][A-Za-z\s,\-]{1,50}?)(?:\s+(?:in|for|from|on|during|\d)|$|,|\?|\.)",
            r"\btrip\s+to\s+([A-Za-z][A-Za-z\s,\-]{1,50})",
            r"\bvisiting\s+([A-Za-z][A-Za-z\s,\-]{1,40})",
            r"\bin\s+([A-Za-z][A-Za-z\s,\-]{1,40}?)(?:\s+(?:for|from|on|in|\d)|$|,)",
            r"\bget\s+to\s+([A-Za-z][A-Za-z\s,\-]{1,50}?)(?:\s|$|\?|\.)",
        ]
        for pat in dest_patterns:
            if m := re.search(pat, q, re.I):
                dest = m.group(1).strip().rstrip(",.?")
                if dest.lower() not in ("the", "a", "my", "find", "cheap", "holiday", "visit"):
                    if intent.origin and dest.lower().startswith(intent.origin.lower()):
                        dest = dest[len(intent.origin) :].strip()
                    if dest and dest.lower() not in ("holiday", "holidays", "go", "travel"):
                        intent.destination = dest
                        intent.wants_suggestions = False  # specific trip requested
                        break

    if m := re.search(r"(\d+)\s*[- ]?day", lower):
        intent.nights = max(int(m.group(1)) - 1, 1)
    elif m := re.search(r"(\d+)\s*nights?", lower):
        intent.nights = int(m.group(1))
    elif "week" in lower:
        intent.nights = 7

    if m := re.search(r"(?:budget|€|eur|euro)\s*(\d[\d,]*)", lower):
        intent.budget_eur = float(m.group(1).replace(",", ""))
    elif m := re.search(r"(\d[\d,]*)\s*(?:€|eur|euros|euro)\b", lower):
        intent.budget_eur = float(m.group(1).replace(",", ""))

    for kw in ("hiking", "food", "history", "wildlife", "beach", "art", "nightlife"):
        if kw in lower:
            intent.interests = kw
            break

    if not intent.wants_suggestions:
        intent.departure_date = _extract_date(q, lower)
        if intent.departure_date and intent.nights:
            d0 = date.fromisoformat(intent.departure_date)
            intent.return_date = (d0 + timedelta(days=intent.nights)).isoformat()

    return intent


def _has_explicit_destination(q: str, lower: str) -> bool:
    """True if query names a specific place despite suggestion wording."""
    if re.search(r"\b(?:trip|fly|plan|go)\s+to\s+[A-Za-z]", q, re.I):
        return True
    if re.search(r"\bto\s+(greenland|lisbon|iceland|japan|sydney|paris|rome|bali|svalbard|ilulissat)", lower):
        return True
    return False


def _extract_date(text: str, lower: str) -> str | None:
    if m := re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", text):
        return m.group(1)

    today = date.today()
    year = today.year

    for name, num in MONTHS.items():
        if re.search(rf"\b{name}\b", lower):
            ym = re.search(rf"\b{name}\b\s*(20\d{{2}})?", lower)
            y = int(ym.group(1)) if ym and ym.group(1) else year
            if not (ym and ym.group(1)) and num < today.month:
                y += 1
            return date(y, num, 15).isoformat()

    return (today + timedelta(days=42)).isoformat()
