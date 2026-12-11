# Module 02 — Claude API Fundamentals

> **Level:** 🟢 Beginner · **Time:** ~5 hours · **Prerequisite:** Modules 00-01

## 🎯 Learning objectives
- Send requests with the Messages API and read the response correctly (`content` blocks, `stop_reason`, `usage`).
- Manage multi-turn conversations; use streaming.
- Tune `effort` and adaptive thinking.
- Get schema-conformant JSON with structured outputs.
- Reduce cost and latency with prompt caching.

---

## 🧠 1. Concept: Everything goes through a single endpoint

```
POST /v1/messages
  model, max_tokens, system, messages[], tools[], output_config{effort, format}, thinking, cache_control
        │
        ▼
Message { content: [ {type:"thinking"}, {type:"text"}, {type:"tool_use"} ... ],
          stop_reason: "end_turn" | "tool_use" | "max_tokens" | "pause_turn" | "refusal",
          usage: {input_tokens, output_tokens, cache_read_input_tokens, ...} }
```

**Key ideas:**
- The `messages` array alternates `user` and `assistant` roles. To continue the conversation you append the previous assistant answer (with all of its `content` blocks!).
- `content` **is a list**; don't read `.text` without checking each block's `type`.
- **Always look at `stop_reason`.** If it's `max_tokens`, the answer was cut off; if it's `refusal`, the model declined for safety reasons; if it's `tool_use`, it wants to call a tool (Module 03).

### 1.1 Effort and thinking

```python
client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    thinking={"type": "adaptive"},          # the model decides how much to think
    output_config={"effort": "high"},       # low | medium | high | xhigh | max
    messages=[...],
)
```

- On Opus 5.5 the **default effort is `medium`**. For hard coding/agent work try `high` or `xhigh`; for simple chat/classification, `low`.
- Thinking content is not returned by default (`display: "omitted"`); if you want to show it to the user, use `thinking={"type": "adaptive", "display": "summarized"}`.

### 1.2 Structured outputs

If you want JSON that matches a schema 100%, use `messages.parse` + Pydantic instead of writing "please return JSON". The model **cannot produce** output that doesn't match the schema.

### 1.3 Prompt caching

The cache is a **prefix match**. Order: `tools` → `system` → `messages`. If a single byte in the prefix changes, nothing after it can be read from the cache.

- The simplest way: add a top-level `cache_control={"type": "ephemeral"}` to the request (automatic caching).
- Put fixed content first (system prompt, tools) and changing content last.
- ⚠️ **Silent cache killers:** `datetime.now()` in the system prompt, a tool list whose order changes, unsorted JSON.
- Verification: `usage.cache_read_input_tokens` must be greater than 0 on the second request.
- Each model has a **minimum cacheable length** (a few hundred to a few thousand tokens); short prefixes are silently not cached.

---

## ⚠️ 2. Outdated-knowledge traps (2025-2026 changes)

Old blog posts and Stack Overflow answers recommend these patterns. They **don't work** on new models:

| Old pattern | Status | Instead |
|---|---|---|
| `thinking={"type":"enabled","budget_tokens":N}` | 400 on Opus 5.5 | `thinking={"type":"adaptive"}` + `effort` |
| `temperature`, `top_p`, `top_k` | 400 on new models and the new API version | Steer with the prompt; for diversity, use different prompts |
| Assistant prefill (ending with an `assistant` message) | 400 | Structured outputs |
| `tool_choice={"type":"any"}` / forced tool | 400 on Opus 5.5 / Sonnet 5.5 | `auto` + an explicit instruction + `strict: true` |
| The `output_format=` parameter (on `create`) | Deprecated | `output_config={"format": ...}` or `messages.parse(output_format=Model)` |
| Adding a date to the model ID (`...-20260401`) | Invalid | Use the ID from the table as-is |

---

## 📍 3. Which feature when?

| Need | Feature |
|---|---|
| The user should see the answer live | **Streaming** |
| Long output (`max_tokens` > ~16K) | **Streaming** (avoids HTTP timeouts) |
| Output that a machine will read | **Structured outputs** |
| The same long system prompt / document over and over | **Prompt caching** |
| Thousands of independent requests, not urgent | **Message Batches** (50% discount) |
| Using the same file in many requests | **Files API** |
| Image/PDF analysis | `image` / `document` content blocks |

---

## 🪜 4. Step by step: a robust API call

1. **Create the client without parameters:** `anthropic.Anthropic()` — it reads the credentials from the environment. ⚠️ Don't embed the key in code.
2. **Choose `max_tokens` generously:** ~16000 for non-streaming requests. If you choose it too low, the answer gets cut off.
3. **Read the response block by block**, separating by `type`.
4. **Check `stop_reason`** and handle every case.
5. **Catch errors by type:** `RateLimitError` → `APIStatusError` → `APIConnectionError`. The SDK already retries twice automatically; don't write your own retry loop.
6. **Log `usage`.** It's the only way to see cost and cache hits.

---

## 💻 5. Examples

| File | Topic |
|---|---|
| [`01_first_request.py`](examples/01_first_request.py) | Basic request, response blocks, `stop_reason`, `usage`, error handling |
| [`02_multi_turn_and_streaming.py`](examples/02_multi_turn_and_streaming.py) | A streaming chatbot in the terminal |
| [`03_structured_output.py`](examples/03_structured_output.py) | Structured outputs with Pydantic |
| [`04_compare_effort.py`](examples/04_compare_effort.py) | Solving the same question at different efforts and comparing tokens/time |
| [`05_prompt_cache.py`](examples/05_prompt_cache.py) | Cache write/read and verification via `usage` |

---

## 🏋️ 6. Exercises

**🟢 E1 — Chat history.** Add a `/reset` command to `02_multi_turn_and_streaming.py` (clears the history) and print the total tokens spent after each turn.

<details><summary>Hint</summary>
`stream.get_final_message().usage` gives each turn's usage; accumulate it in a counter. When `/reset` arrives, `history = []`.
</details>

**🟡 E2 — Invoice extractor.** Write a script that extracts (`company`, `date`, `items[{name, quantity, unit_price}]`, `total`) from a free-text invoice. Then compare `total` with `sum(quantity*unit_price)` in Python; warn if they don't match.

<details><summary>Solution skeleton</summary>

```python
from pydantic import BaseModel
class Item(BaseModel):
    name: str; quantity: float; unit_price: float
class Invoice(BaseModel):
    company: str; date: str; items: list[Item]; total: float

r = client.messages.parse(model=MODEL, max_tokens=4000, output_format=Invoice,
        messages=[{"role": "user", "content": f"Extract the invoice:\n<invoice>{text}</invoice>"}])
inv = r.parsed_output
computed = sum(i.quantity * i.unit_price for i in inv.items)
if abs(computed - inv.total) > 0.01: print("⚠️ total doesn't match", computed, inv.total)
```
Lesson: **Verify LLM output with deterministic code.** The schema guarantees the format, not the correctness.
</details>

**🔴 E3 — Cache-killer hunt.** Add `f"Today: {datetime.now()}"` to the beginning of the system prompt in `05_prompt_cache.py`. Look at `cache_read_input_tokens` across two calls. Then move the date out of the system prompt and into the **last user message**. What changed? Why?

<details><summary>Explanation</summary>
Because the timestamp changes within seconds, the prefix is different on every request → the cache is never read. Moving the variable content after the last cache point (to the end of the message) keeps the prefix fixed and the cache gets read.
</details>

---

## ✅ 7. Test yourself

1. What do you do when you get `stop_reason == "max_tokens"`?
2. Do structured outputs guarantee that the JSON is *correct*?
3. Why is the cache a "prefix match", and how does that affect your design?
4. What do you do if you want to turn off thinking on Opus 5.5?

<details><summary>Answers</summary>

1. Increase `max_tokens` or switch to streaming; I don't treat a truncated answer as a complete one.
2. No; they only guarantee conformance to the schema. I verify content correctness separately.
3. The model processes tokens in order; if the earlier part is identical, the intermediate state can be reused. So fixed content goes first, variable content last.
4. I can't (it returns 400); I lower `effort` to `low`.
</details>

## 📌 Summary
- Response = list of blocks + `stop_reason` + `usage`. Always read all three.
- Balance quality/cost with adaptive thinking + `effort`.
- If a machine will read it, use structured outputs; check correctness with code.
- Caching is an architectural decision: fixed first, variable last.

➡️ Next: [Module 03 — Tool Use](../03-tool-use/)
