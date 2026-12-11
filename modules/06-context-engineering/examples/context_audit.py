"""Module 06 — Context audit: measure, mask, compact.

1) Measures the cost of context components with count_tokens.
2) A pure Python function that masks old tool_results (no API call).
3) Manual compaction: has Claude summarize the history and builds a new, short history.
"""
import copy
import json
import os

import anthropic

MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")
client = anthropic.Anthropic()


# ---------- 1) MEASURE ----------
def count_tokens(system: str = "", tools: list | None = None, messages: list | None = None) -> int:
    params = dict(model=MODEL, messages=messages or [{"role": "user", "content": "."}])
    if system:
        params["system"] = system
    if tools:
        params["tools"] = tools
    return client.messages.count_tokens(**params).input_tokens


# ---------- 2) MASK ----------
def mask_old_results(messages: list[dict], keep_last_n_turns: int = 3) -> list[dict]:
    """Replaces the content of every tool_result except the last N turns with a short placeholder.

    Note: This changes the prefix → the prompt cache breaks. Don't call it every turn; call it when a threshold is exceeded.
    """
    new = copy.deepcopy(messages)
    # indexes of user messages containing tool_results
    result_indexes = [i for i, m in enumerate(new)
                      if m["role"] == "user" and isinstance(m["content"], list)
                      and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in m["content"])]
    for i in result_indexes[:-keep_last_n_turns] if keep_last_n_turns else result_indexes:
        for b in new[i]["content"]:
            if b.get("type") == "tool_result" and isinstance(b.get("content"), str):
                b["content"] = f"[old tool output cleared: {len(b['content'])} characters]"
    return new


# ---------- 3) COMPACT ----------
SUMMARY_INSTRUCTIONS = """Summarize the agent work history below for another agent that will continue where it left off.
You MUST keep: the goal, the decisions made and their reasons, the files changed, unresolved errors, the next step.
DROP: raw tool output, repetitions, attempts that are no longer valid.
<history>
{history}
</history>"""


def compact(messages: list[dict]) -> list[dict]:
    history_text = json.dumps(messages, ensure_ascii=False, default=str)[:200_000]
    r = client.messages.create(model=MODEL, max_tokens=4000,
                               messages=[{"role": "user", "content": SUMMARY_INSTRUCTIONS.format(history=history_text)}])
    summary = "".join(b.text for b in r.content if b.type == "text")
    return [{"role": "user", "content": f"<summary_of_previous_work>\n{summary}\n</summary_of_previous_work>\n"
                                        "Continue from this summary."}]


if __name__ == "__main__":
    # A fake agent history: 6 turns, large tool outputs
    fake = [{"role": "user", "content": "Find the root cause of the errors in app.log."}]
    for turn in range(6):
        fake.append({"role": "assistant", "content": [
            {"type": "tool_use", "id": f"t{turn}", "name": "search_logs", "input": {"pattern": f"ERROR-{turn}"}}]})
        fake.append({"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": f"t{turn}",
             "content": "\n".join(f"2026-12-0{turn + 1} 10:{i:02d} ERROR-{turn} db timeout pool=10" for i in range(200))}]})
    tools = [{"name": "search_logs", "description": "Searches the log for a pattern.",
              "input_schema": {"type": "object", "properties": {"pattern": {"type": "string"}}, "required": ["pattern"]}}]
    # The last message must be from the user; add a short user message for the measurement
    measured = fake + [{"role": "assistant", "content": "Looking into it."}, {"role": "user", "content": "Continue."}]

    print("System+tools alone   :", count_tokens(system="You are a log analyst.", tools=tools))
    print("Full history         :", count_tokens(system="You are a log analyst.", tools=tools, messages=measured))
    masked = mask_old_results(measured, keep_last_n_turns=2)
    print("Masked history       :", count_tokens(system="You are a log analyst.", tools=tools, messages=masked))
    summary = compact(fake)
    print("Compacted history    :", count_tokens(system="You are a log analyst.", tools=tools, messages=summary))
    print("\nSummary:\n", summary[0]["content"][:1200])
