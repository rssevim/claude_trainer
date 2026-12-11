"""Module 01 — Runs the same task with a weak and a strong prompt and compares them.

Run:  python modules/01-prompt-engineering/examples/compare_prompts.py
"""
import os

import anthropic

MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")
client = anthropic.Anthropic()

REVIEW = (
    "The headphones sound really great, the bass is strong. But out of the box the left earbud "
    "wouldn't charge, and I waited 2 weeks for a replacement. The new one works fine. The case looks a bit cheap too."
)

WEAK_PROMPT = f"Analyze this review: {REVIEW}"

STRONG_SYSTEM = (
    "You work for the product team of an e-commerce site. The team derives weekly improvement "
    "priorities from customer reviews; your analysis will go into a table, so write it in a "
    "short and consistent format."
)
STRONG_PROMPT = f"""<review>
{REVIEW}
</review>

Analyze the review and respond in exactly this format:
sentiment: positive | negative | mixed
topics: comma-separated product/service features
actionable_suggestion: the one concrete thing the product team could do

Rely only on what the review says; don't guess at problems that aren't in the review."""


def run(title: str, prompt: str, system: str | None = None) -> None:
    params = dict(model=MODEL, max_tokens=2000,
                  messages=[{"role": "user", "content": prompt}])
    if system:
        params["system"] = system
    response = client.messages.create(**params)
    text = "".join(b.text for b in response.content if b.type == "text")
    print(f"\n===== {title} =====\n{text}")
    print(f"[tokens] input={response.usage.input_tokens} output={response.usage.output_tokens}")


if __name__ == "__main__":
    run("WEAK PROMPT", WEAK_PROMPT)
    run("STRONG PROMPT", STRONG_PROMPT, STRONG_SYSTEM)
    print("\nQuestion: Which one could you automatically load into a table? Why?")
