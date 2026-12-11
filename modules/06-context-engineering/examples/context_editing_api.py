"""Module 06 — The API's context editing feature (beta).

The `clear_tool_uses_20250919` strategy clears old tool results on the SERVER side before the
model sees the request. Your own `messages` list doesn't change; the model just sees less.

This is NOT compaction (compaction summarizes; context editing deletes).

Note: By default the strategy only kicks in once the context exceeds a certain threshold. In this
small demo the clearing may not trigger; for settings like the threshold and the number of turns to
keep, see the "Context editing" page in the current docs and play with the parameters
(Exercise: trigger the clearing).
"""
import os

import anthropic

MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")
client = anthropic.Anthropic()

TOOLS = [{
    "name": "fetch_page",
    "description": "Returns the full text of a documentation page.",
    "input_schema": {"type": "object", "properties": {"page": {"type": "string"}},
                     "required": ["page"], "additionalProperties": False},
}]


def fetch_page(page: str) -> str:
    return f"[{page}] " + ("This page is long documentation content. " * 400)


messages = [{"role": "user", "content":
             "Fetch the installation, configuration and faq pages in order, then summarize each in one sentence."}]

for turn in range(8):
    r = client.beta.messages.create(
        model=MODEL,
        max_tokens=8000,
        betas=["context-management-2025-06-27"],
        context_management={"edits": [{"type": "clear_tool_uses_20250919"}]},
        tools=TOOLS,
        messages=messages,
    )
    print(f"[turn {turn + 1}] stop={r.stop_reason} input_tokens={r.usage.input_tokens}")
    messages.append({"role": "assistant", "content": r.content})
    if r.stop_reason != "tool_use":
        print("".join(b.text for b in r.content if b.type == "text"))
        break
    messages.append({"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": b.id, "content": fetch_page(**b.input)}
        for b in r.content if b.type == "tool_use"]})
