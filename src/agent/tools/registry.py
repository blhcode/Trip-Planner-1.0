"""Tool definitions and execution for the holiday planning agent."""

from __future__ import annotations

import json
from typing import Any

from src.agent.tools import attractions, free_tickets, hotels, routing, transport

TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "search_flights",
            "description": "Search flight prices and availability between two places. Use IATA codes or city names.",
            "parameters": {
                "type": "object",
                "properties": {
                    "origin": {"type": "string", "description": "Departure city or IATA code (e.g. LON, London)"},
                    "destination": {"type": "string", "description": "Arrival city or IATA code"},
                    "departure_date": {"type": "string", "description": "YYYY-MM-DD"},
                    "return_date": {"type": "string", "description": "YYYY-MM-DD for round trip, omit for one-way"},
                    "adults": {"type": "integer", "default": 1},
                },
                "required": ["origin", "destination", "departure_date"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_ground_transport",
            "description": "Find trains, buses, and ferries between two places including nearby stations and ports.",
            "parameters": {
                "type": "object",
                "properties": {
                    "origin": {"type": "string"},
                    "destination": {"type": "string"},
                },
                "required": ["origin", "destination"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_hotels",
            "description": "Search hotels with prices for a destination and date range.",
            "parameters": {
                "type": "object",
                "properties": {
                    "destination": {"type": "string"},
                    "check_in": {"type": "string", "description": "YYYY-MM-DD"},
                    "check_out": {"type": "string", "description": "YYYY-MM-DD"},
                    "adults": {"type": "integer", "default": 1},
                    "budget_per_night_eur": {"type": "number", "description": "Optional max price per night in EUR"},
                },
                "required": ["destination", "check_in", "check_out"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "find_places_of_interest",
            "description": "Discover attractions, nature, culture, and activities at a destination.",
            "parameters": {
                "type": "object",
                "properties": {
                    "destination": {"type": "string"},
                    "interests": {"type": "string", "description": "e.g. hiking, food, history, wildlife"},
                    "radius_km": {"type": "integer", "default": 15},
                },
                "required": ["destination"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_free_transport_options",
            "description": "Check rail passes, free city transit, award seats, and discounted transport for a route.",
            "parameters": {
                "type": "object",
                "properties": {
                    "origin": {"type": "string"},
                    "destination": {"type": "string"},
                    "travel_date": {"type": "string", "description": "YYYY-MM-DD optional"},
                    "has_rail_pass": {"type": "string", "description": "e.g. Interrail, Eurail, JR Pass"},
                },
                "required": ["origin", "destination"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "plan_journey_to_remote_place",
            "description": (
                "Plan multi-leg journeys to remote destinations (Greenland, Svalbard, Patagonia, etc.) "
                "with flights, ferries, helicopters, and local operators."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "origin": {"type": "string"},
                    "destination": {"type": "string"},
                    "departure_date": {"type": "string", "description": "YYYY-MM-DD"},
                    "return_date": {"type": "string"},
                    "flexibility": {"type": "string", "enum": ["strict", "moderate", "flexible"]},
                },
                "required": ["origin", "destination", "departure_date"],
            },
        },
    },
]


async def execute_tool(name: str, arguments: dict[str, Any]) -> str:
    """Run a tool by name and return JSON string result."""
    try:
        if name == "search_flights":
            result = await transport.search_flights(**arguments)
        elif name == "search_ground_transport":
            result = await transport.search_ground_transport(**arguments)
        elif name == "search_hotels":
            result = await hotels.search_hotels(**arguments)
        elif name == "find_places_of_interest":
            result = await attractions.find_places_of_interest(**arguments)
        elif name == "check_free_transport_options":
            result = await free_tickets.check_free_transport_options(**arguments)
        elif name == "plan_journey_to_remote_place":
            result = await routing.plan_journey_to_remote_place(**arguments)
        else:
            result = {"error": f"Unknown tool: {name}"}
    except Exception as exc:
        result = {"error": str(exc), "tool": name, "arguments": arguments}

    return json.dumps(result, default=str)
