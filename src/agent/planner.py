"""Holiday planning AI agent with tool use."""

from __future__ import annotations

import json
from datetime import date
from typing import Any

from openai import AsyncOpenAI

from src.agent.prompts import SYSTEM_PROMPT
from src.agent.tools.registry import TOOL_DEFINITIONS, execute_tool
from src.config import settings

MAX_TOOL_ROUNDS = 8


class TripPlannerAgent:
    def __init__(self) -> None:
        if not settings.openai_api_key:
            raise ValueError(
                "OPENAI_API_KEY is required. Copy .env.example to .env and add your key."
            )
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = settings.llm_model

    async def chat(
        self,
        messages: list[dict[str, str]],
        user_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Run agent loop: LLM may call tools until it produces a final answer.
        Returns assistant message and optional tool trace for debugging.
        """
        today = date.today().isoformat()
        system = SYSTEM_PROMPT + f"\n\nToday's date: {today}."
        if user_context:
            system += f"\nUser context: {json.dumps(user_context)}"

        api_messages: list[dict[str, Any]] = [{"role": "system", "content": system}]
        for msg in messages:
            api_messages.append({"role": msg["role"], "content": msg["content"]})

        tool_trace: list[dict[str, Any]] = []

        for _ in range(MAX_TOOL_ROUNDS):
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=api_messages,
                tools=TOOL_DEFINITIONS,
                tool_choice="auto",
            )
            choice = response.choices[0]
            assistant_msg = choice.message

            if assistant_msg.tool_calls:
                api_messages.append(
                    {
                        "role": "assistant",
                        "content": assistant_msg.content or "",
                        "tool_calls": [
                            {
                                "id": tc.id,
                                "type": "function",
                                "function": {
                                    "name": tc.function.name,
                                    "arguments": tc.function.arguments,
                                },
                            }
                            for tc in assistant_msg.tool_calls
                        ],
                    }
                )
                for tc in assistant_msg.tool_calls:
                    args = json.loads(tc.function.arguments or "{}")
                    result = await execute_tool(tc.function.name, args)
                    tool_trace.append(
                        {"tool": tc.function.name, "arguments": args, "result_preview": result[:500]}
                    )
                    api_messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tc.id,
                            "content": result,
                        }
                    )
                continue

            return {
                "role": "assistant",
                "content": assistant_msg.content or "",
                "tool_trace": tool_trace,
            }

        return {
            "role": "assistant",
            "content": "I've gathered a lot of information but need to simplify. Could you ask about one aspect at a time (flights, hotels, or activities)?",
            "tool_trace": tool_trace,
        }
