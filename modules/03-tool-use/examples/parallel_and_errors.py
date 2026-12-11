"""Module 03 — Parallel tool calls and error feedback with is_error.

Observe: Claude may ask for the weather in three cities as three tool_use blocks in a SINGLE answer.
Since "Atlantis" is unknown, we return is_error=True for that call; Claude handles it in its answer.
"""
import os
from concurrent.futures import ThreadPoolExecutor

import anthropic

MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")
client = anthropic.Anthropic()

WEATHER = {"london": "14°C, rainy", "edinburgh": "3°C, snowy", "brighton": "18°C, sunny"}


class ToolError(Exception):
    pass


def get_weather(city: str) -> str:
    conditions = WEATHER.get(city.lower())
    if conditions is None:
        raise ToolError(f"No data for '{city}'. Supported cities: {', '.join(WEATHER)}.")
    return f"{city}: {conditions}"


TOOLS = [{
    "name": "get_weather",
    "description": "Returns the current weather for a single UK city. If several cities are "
                   "asked about, call it separately for each city.",
    "input_schema": {
        "type": "object",
        "properties": {"city": {"type": "string"}},
        "required": ["city"],
        "additionalProperties": False,
    },
    "strict": True,
}]


def run(block) -> dict:
    try:
        content = get_weather(**block.input)
        return {"type": "tool_result", "tool_use_id": block.id, "content": content}
    except ToolError as e:
        return {"type": "tool_result", "tool_use_id": block.id, "content": str(e), "is_error": True}


messages = [{"role": "user", "content": "What's the weather like in London, Edinburgh and Atlantis?"}]
r = client.messages.create(model=MODEL, max_tokens=4000, tools=TOOLS, messages=messages)
calls = [b for b in r.content if b.type == "tool_use"]
print(f"Claude requested {len(calls)} tool calls:", [c.input for c in calls])

# Run the tools concurrently; return the results in a SINGLE user message.
with ThreadPoolExecutor() as pool:
    results = list(pool.map(run, calls))

messages += [{"role": "assistant", "content": r.content},
             {"role": "user", "content": results}]
r2 = client.messages.create(model=MODEL, max_tokens=4000, tools=TOOLS, messages=messages)
print("\nAnswer:", "".join(b.text for b in r2.content if b.type == "text"))
