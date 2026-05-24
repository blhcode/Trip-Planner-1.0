"""FastAPI server for the Trip Planner."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.planner.trip_planner import TripPlanner

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"
APP_VERSION = "3.1.0"

app = FastAPI(title="Trip Planner", version=APP_VERSION)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_planner = TripPlanner()


class ChatMessage(BaseModel):
    role: str = Field(pattern="^(user|assistant)$")
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    origin: str | None = None
    budget_eur: float | None = None


class ChatResponse(BaseModel):
    message: ChatMessage
    plan: dict[str, Any] | None = None


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "version": APP_VERSION,
        "mode": "structured_recommendations",
        "requires_api_keys": False,
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    if not req.messages:
        raise HTTPException(status_code=400, detail="messages required")
    if req.messages[-1].role != "user":
        raise HTTPException(status_code=400, detail="Last message must be from user")

    query = req.messages[-1].content
    if req.budget_eur and "budget" not in query.lower() and "€" not in query:
        query = f"{query} budget €{req.budget_eur:.0f}"

    plan = await _planner.plan(query, header_origin=req.origin)
    plan_dict = plan.to_dict()
    summary = _plan_to_summary(plan_dict)

    return ChatResponse(
        message=ChatMessage(role="assistant", content=summary),
        plan=plan_dict,
    )


def _plan_to_summary(plan: dict[str, Any]) -> str:
    if plan.get("error"):
        return plan["error"]
    if plan.get("mode") == "suggestions":
        return "Here are some holiday ideas — pick one and include your departure city."
    route = plan.get("recommended_route")
    if route:
        dest = plan.get("destination", "")
        airlines = ", ".join(route["legs"][0]["airlines"]) if route.get("legs") else ""
        return f"Best route to {dest}: {route['name']}. Airlines: {airlines}."
    return plan.get("note") or "Trip plan ready."


@app.get("/")
async def index():
    return FileResponse(FRONTEND_DIR / "index.html")


app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")
