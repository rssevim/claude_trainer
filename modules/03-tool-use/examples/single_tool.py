"""Module 03 — One tool, one round. Prints the tool_use → tool_result exchange step by step."""
import json
import os

import anthropic

MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")
client = anthropic.Anthropic()

# Fake data: in real life this comes from an API.
RATES = {"EUR": 1.17, "GBP": 1.34, "JPY": 0.0066}


def get_exchange_rate(currency: str) -> str:
    rate = RATES.get(currency.upper())
    if rate is None:
        return json.dumps({"error": f"'{currency}' is unknown. Supported: {list(RATES)}"})
    return json.dumps({"currency": currency.upper(), "usd_value": rate})


TOOLS = [{
    "name": "get_exchange_rate",
    "description": (
        "Returns the current US dollar value of one unit of a foreign currency. Use it when the "
        "user asks for an exchange rate or a conversion to USD is needed. Input must be an ISO 4217 code."
    ),
    "input_schema": {
        "type": "object",
        "properties": {"currency": {"type": "string", "description": "ISO code, e.g. EUR, GBP"}},
        "required": ["currency"],
        "additionalProperties": False,
    },
    "strict": True,
}]

messages = [{"role": "user", "content": "How many dollars is 250 euros?"}]

# --- Call 1: does Claude want to use a tool? ---
r1 = client.messages.create(model=MODEL, max_tokens=4000, tools=TOOLS, messages=messages)
print("1) stop_reason:", r1.stop_reason)

tool_results = []
for block in r1.content:
    if block.type == "tool_use":
        print(f"   Claude asked for: {block.name}({block.input})  id={block.id}")
        result = get_exchange_rate(**block.input)          # WE RUN THE TOOL
        print(f"   We ran it → {result}")
        tool_results.append({"type": "tool_result", "tool_use_id": block.id, "content": result})

if not tool_results:
    raise SystemExit("Claude didn't call a tool; check the description or the question.")

# --- Call 2: send back the assistant's answer + the tool results ---
messages.append({"role": "assistant", "content": r1.content})
messages.append({"role": "user", "content": tool_results})
r2 = client.messages.create(model=MODEL, max_tokens=4000, tools=TOOLS, messages=messages)
print("2) stop_reason:", r2.stop_reason)
print("   Answer:", "".join(b.text for b in r2.content if b.type == "text"))
