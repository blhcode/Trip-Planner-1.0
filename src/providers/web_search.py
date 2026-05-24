"""Free web search via DuckDuckGo — no API key required."""

from __future__ import annotations

from typing import Any

try:
    from duckduckgo_search import DDGS
except ImportError:
    DDGS = None  # type: ignore[misc, assignment]


def search_web(
    query: str,
    max_results: int = 8,
    region: str = "wt-wt",
) -> list[dict[str, str]]:
    """Return title, url, snippet for a web search query."""
    if DDGS is None:
        return [{"title": "Search unavailable", "url": "", "snippet": "Install duckduckgo-search package."}]

    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, region=region, max_results=max_results))
    except Exception as exc:
        return [{"title": "Search failed", "url": "", "snippet": str(exc)}]

    return [
        {
            "title": r.get("title", ""),
            "url": r.get("href", r.get("link", "")),
            "snippet": r.get("body", r.get("snippet", "")),
        }
        for r in results
        if r.get("title") or r.get("href") or r.get("link")
    ]


async def search_web_async(
    query: str,
    max_results: int = 8,
) -> list[dict[str, str]]:
    import asyncio

    return await asyncio.to_thread(search_web, query, max_results)
