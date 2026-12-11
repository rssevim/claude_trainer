"""Module 02 / Example 3 — Structured outputs: output guaranteed to match a Pydantic schema."""
import os
from typing import Literal

import anthropic
from pydantic import BaseModel, Field

MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")
client = anthropic.Anthropic()


class SupportTicket(BaseModel):
    category: Literal["billing", "technical", "cancellation", "other"]
    urgency: Literal["low", "medium", "high"]
    summary: str = Field(description="One-sentence summary")
    what_the_customer_wants: str


EMAIL = """Hi, I haven't been able to log in to the app for three days, I keep getting a
'session expired' error. I have an important presentation tomorrow morning and need my reports. Urgent help please!
- Alice"""

response = client.messages.parse(
    model=MODEL,
    max_tokens=4000,
    system="You classify incoming emails for the support team of a SaaS company.",
    messages=[{"role": "user", "content": f"<email>\n{EMAIL}\n</email>"}],
    output_format=SupportTicket,
)

ticket: SupportTicket = response.parsed_output  # a validated Pydantic object
print(ticket.model_dump_json(indent=2))

# The schema guarantees the format; still check business rules in code:
if ticket.urgency == "high":
    print("→ Routing to the on-call engineer.")
