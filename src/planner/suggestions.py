"""Holiday destination ideas — no departure city required."""

from __future__ import annotations

from dataclasses import dataclass

from src.planner.models import SuggestionOut


@dataclass
class _Idea:
    name: str
    type: str
    why: str
    best_time: str
    budget_hint: str
    tags: set[str]


IDEAS: list[_Idea] = [
    _Idea("Lisbon, Portugal", "City break", "Sunny, affordable, great food and nightlife.", "Apr–Oct", "€€", {"food", "beach", "culture", "nightlife"}),
    _Idea("Ilulissat, Greenland", "Adventure", "Icebergs, midnight sun, one of the world's most unique landscapes.", "Jun–Aug", "€€€€", {"adventure", "wildlife", "remote", "hiking"}),
    _Idea("Reykjavik & Iceland", "Nature", "Waterfalls, hot springs, northern lights in winter.", "Jun–Aug or Feb–Mar", "€€€", {"adventure", "wildlife", "remote"}),
    _Idea("Kyoto, Japan", "Culture", "Temples, gardens, food markets; pair with Tokyo.", "Mar–May, Oct–Nov", "€€€", {"culture", "food", "history"}),
    _Idea("Santorini, Greece", "Beach", "Cliff towns, sunsets, island hopping.", "May–Sep", "€€€", {"beach", "romantic"}),
    _Idea("Patagonia, Chile/Argentina", "Adventure", "Torres del Paine, glaciers, hiking at the end of the world.", "Nov–Mar", "€€€€", {"hiking", "adventure", "remote", "wildlife"}),
    _Idea("Longyearbyen, Svalbard", "Arctic", "Midnight sun, polar bears, dog sledding.", "Mar–Sep", "€€€€", {"adventure", "remote", "wildlife"}),
    _Idea("Barcelona, Spain", "City break", "Architecture, beaches, tapas.", "Apr–Jun, Sep–Oct", "€€", {"food", "beach", "culture", "nightlife", "art"}),
    _Idea("Bali, Indonesia", "Beach", "Rice terraces, surf, wellness retreats.", "Apr–Oct", "€€", {"beach", "food", "culture"}),
    _Idea("Rome, Italy", "Culture", "Ancient history, world-class food, walkable centre.", "Apr–Jun, Sep–Oct", "€€", {"history", "food", "culture"}),
    _Idea("Faroe Islands", "Remote", "Dramatic cliffs, puffins, Nordic village life.", "Jun–Aug", "€€€", {"adventure", "remote", "hiking", "wildlife"}),
    _Idea("Morocco (Marrakech & Sahara)", "Adventure", "Medinas, desert camps, Atlas Mountains.", "Oct–Apr", "€€", {"culture", "adventure", "food"}),
]


def get_suggestions(interests: str | None = None, limit: int = 8) -> list[SuggestionOut]:
    pool = IDEAS
    if interests:
        tagged = [i for i in IDEAS if interests in i.tags]
        pool = tagged if tagged else IDEAS

    return [
        SuggestionOut(
            name=idea.name,
            type=idea.type,
            why=idea.why,
            best_time=idea.best_time,
            budget_hint=idea.budget_hint,
        )
        for idea in pool[:limit]
    ]
