"""Module 02 / Example 1 — First request: response blocks, stop_reason, usage and error handling."""
import os

import anthropic

MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")

# Parameterless client: finds ANTHROPIC_API_KEY or the `ant auth login` profile by itself.
client = anthropic.Anthropic()

try:
    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        system="You are a software instructor who gives short, clear answers.",
        messages=[{"role": "user", "content": "Explain the difference between an agent and a workflow in 2 sentences."}],
    )
except anthropic.RateLimitError:
    raise SystemExit("You hit the rate limit; wait a bit and try again.")
except anthropic.APIStatusError as e:
    raise SystemExit(f"The API returned an error: {e.status_code} {e.message}")
except anthropic.APIConnectionError:
    raise SystemExit("Could not establish a network connection.")

# 1) content is a list: look at each block's type.
for block in response.content:
    if block.type == "text":
        print("ANSWER:", block.text)
    elif block.type == "thinking":
        print("(a thinking block arrived; by default its content comes back empty)")

# 2) Always check stop_reason.
if response.stop_reason == "max_tokens":
    print("⚠️ The answer was cut off at the max_tokens limit!")
elif response.stop_reason == "refusal":
    print("⚠️ The model declined the request:", response.stop_details)

# 3) usage: the single source of truth for cost and caching.
u = response.usage
print(f"stop_reason={response.stop_reason}  input={u.input_tokens}  output={u.output_tokens}")
cost = u.input_tokens * 4 / 1e6 + u.output_tokens * 20 / 1e6  # Opus 5.5 pricing
print(f"Approximate cost (at Opus 5.5 pricing): ${cost:.5f}")
