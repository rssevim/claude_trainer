"""Module 02 / Example 4 — Solve the same question at different effort levels and compare.

Goal: OBSERVE how effort affects tokens, time and quality. Don't generalize from a single question;
make the real decision with an eval set, as in Module 14.
"""
import os
import time

import anthropic

MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")
client = anthropic.Anthropic()

QUESTION = (
    "A staircase has 12 steps. You can climb 1, 2 or 3 steps at a time, but you can't climb "
    "3 steps twice in a row. In how many different ways can you climb it? Give the result and a short justification."
)

for effort in ["low", "medium", "high"]:
    t0 = time.time()
    r = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        thinking={"type": "adaptive"},
        output_config={"effort": effort},
        messages=[{"role": "user", "content": QUESTION}],
    )
    elapsed = time.time() - t0
    text = "".join(b.text for b in r.content if b.type == "text")
    print(f"\n--- effort={effort}  time={elapsed:.1f}s  output_tokens={r.usage.output_tokens} ---")
    print(text[:600])
