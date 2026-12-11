"""Module 02 / Example 5 — Verifying prompt caching with the usage fields.

The first call WRITES to the cache (cache_creation_input_tokens > 0),
the second call READS from the cache (cache_read_input_tokens > 0).
"""
import os

import anthropic

MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")
client = anthropic.Anthropic()

# For caching to work the prefix must exceed the minimum length; we simulate a long, FIXED handbook.
HANDBOOK = "\n".join(
    f"Rule {i}: If the customer request matches scenario number {i}, first verify identity, "
    f"then check the record, finally propose a solution and tag the request."
    for i in range(1, 400)
)
SYSTEM = f"You are a support assistant. Follow the handbook below.\n<handbook>\n{HANDBOOK}\n</handbook>"


def ask(question: str) -> None:
    r = client.messages.create(
        model=MODEL,
        max_tokens=1000,
        cache_control={"type": "ephemeral"},   # automatic caching: cache up to the last eligible point
        system=SYSTEM,                          # FIXED part first
        messages=[{"role": "user", "content": question}],  # VARIABLE part last
    )
    u = r.usage
    print(f"question={question[:30]!r:35} input={u.input_tokens:6} "
          f"cache_write={u.cache_creation_input_tokens or 0:6} "
          f"cache_read={u.cache_read_input_tokens or 0:6}")


ask("What does Rule 17 say?")
ask("Summarize Rule 250.")   # cache_read should be > 0 on the second call
print("\nIf cache_read is zero on the second line: the prefix changed or it was below the minimum length.")
