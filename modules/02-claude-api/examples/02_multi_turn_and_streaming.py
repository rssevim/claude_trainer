"""Module 02 / Example 2 — Multi-turn, streaming terminal chat.

Key lesson: the API is stateless. "Memory" = the `history` list we send back on every turn.
To quit: /quit
"""
import os

import anthropic

MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")
client = anthropic.Anthropic()

SYSTEM = "You are a patient Python teacher. Keep your answers short and give small code examples."
history: list[dict] = []

while True:
    question = input("\nYou> ").strip()
    if question == "/quit":
        break
    if not question:
        continue
    history.append({"role": "user", "content": question})

    print("Claude> ", end="", flush=True)
    with client.messages.stream(
        model=MODEL,
        max_tokens=64000,          # we can be generous with streaming
        system=SYSTEM,
        messages=history,
        output_config={"effort": "low"},  # low effort is enough for chat, and fast
    ) as stream:
        for chunk in stream.text_stream:
            print(chunk, end="", flush=True)
        final = stream.get_final_message()

    # Append ALL of the assistant's content blocks (not just the text) to the history.
    history.append({"role": "assistant", "content": final.content})
    print(f"\n[input={final.usage.input_tokens} output={final.usage.output_tokens}]")
