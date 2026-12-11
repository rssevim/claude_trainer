# Module 03 — Tool Use

> **Level:** 🟡 Intermediate · **Time:** ~5 hours · **Prerequisite:** Module 02

## 🎯 Learning objectives
- Define a tool with JSON Schema and write a good **tool description**.
- Set up the `tool_use` → `tool_result` exchange correctly.
- Handle parallel tool calls, errors (`is_error`) and `strict: true`.
- Know the difference between client tools and server tools (web search, code execution).

---

## 🧠 1. Concept: Claude doesn't run the tool, it *asks* for it to be run

```
 You (application)                               Claude
 ─────────────────                               ──────
 messages + tools ───────────────────────────▶   "I want to call the get_weather tool with this input"
                                                 stop_reason = "tool_use"
                                                 content = [text?, tool_use{id, name, input}]
 YOU run the tool
 tool_result{tool_use_id, content} ──────────▶   reads the result, writes the answer
                                                 stop_reason = "end_turn"
```

This distinction is very important: **security, permissions and validation live in your code.** Claude only declares intent.

### 1.1 Tool definition

```python
{
  "name": "check_stock",
  "description": "Returns the current stock count of a product in the warehouse. Use it when the "
                 "user asks whether a product is available or how many are left. "
                 "Does NOT return price information; use the check_price tool for prices.",
  "input_schema": {
    "type": "object",
    "properties": {
      "product_code": {"type": "string", "description": "SKU, e.g. 'TSHRT-001-M'"},
      "warehouse": {"type": "string", "enum": ["london", "manchester", "leeds"]}
    },
    "required": ["product_code"],
    "additionalProperties": False
  },
  "strict": True
}
```

### 1.2 A good tool description = half of agent quality

A tool description is a prompt. It should include:
- **What it does** and what it **returns**.
- **When** to use it (and when *not* to — if it's confusable with similar tools).
- The **format** of the parameters, with examples.
- Limitations (page size, time range, etc.).

### 1.3 Tool design principles (ACI: Agent-Computer Interface)

Put as much effort into the tool interface for an agent as you would into designing a good UI for humans:

1. **Few but powerful tools.** 8 tools that fit the workflow instead of 40 thin API wrappers. (`schedule_meeting` instead of `list_users` + `list_events` + `create_event`.)
2. **Meaningful, short outputs.** Names instead of a list of UUIDs; paginated and filtered results instead of 10,000 rows. If needed, a `detail: "summary" | "full"` parameter.
3. **Guiding error messages.** Not `"Error 400"` but `"Invalid date format: '12/31'. Use YYYY-MM-DD, e.g. 2026-12-31."` The model learns from the error and fixes it.
4. **Make mistakes hard** (poka-yoke): ask for absolute paths instead of relative ones, use enums, `strict: true`.
5. **Namespacing:** `github_search_issues`, `jira_search_issues` — prevents confusion.

### 1.4 Parallel calls and errors

- Claude can return **multiple `tool_use`** blocks in a single answer. Run them all and send **all the `tool_result`s back in a single `user` message**. ⚠️ Splitting them into separate messages "teaches" Claude not to make parallel calls.
- If a tool blew up, don't drop the result; send `{"type": "tool_result", "tool_use_id": ..., "content": "Error: ...", "is_error": True}`.
- Every `tool_use` block **must** have a matching `tool_result`; otherwise the API returns 400.

### 1.5 Tool types

| Type | Who runs it? | Example |
|---|---|---|
| **Client (user-defined) tools** | You | Database query, internal API |
| **Anthropic-defined client tools** | You (Anthropic provides the schema) | `bash`, `text_editor`, `memory`, computer use |
| **Server tools** | Anthropic | `web_search`, `web_fetch`, `code_execution` |
| **MCP tools** | An MCP server | Module 11 |

---

## 📍 2. When to use it

- When the model needs **current or private data** (stock, a user record).
- When the model needs to **take action in the world** (send an email, write a file).
- When **computation/accuracy** is required (math, date arithmetic → run code).

**When it's not needed:** If you only want output in JSON format, use **structured outputs**, not a tool. (It used to be a common trick to "define a fake tool and force a call to it"; now it's both unnecessary and a forced `tool_choice` returns 400 on new models.)

## ⚖️ 3. Advantages / pitfalls

| ✅ Advantage | ⚠️ Pitfall |
|---|---|
| Connects the model to the real world | Every tool definition takes up context (many tools = expensive and confusing) |
| Leaves deterministic work to code | A bad description → the wrong tool gets chosen |
| Validation and permissions stay in code | Large tool outputs fill up the context |
| | Text in tool output = **untrusted input** (prompt injection) |

---

## 🪜 4. Step by step: integrating a tool

1. **Write and test the function first** (without the LLM). ⚠️ Mistaking tool bugs for LLM mistakes is the most common time sink.
2. **Write the schema**, with `required` + `additionalProperties: false` + `strict: true`.
3. **Write the description**: what, when, when not, format.
4. **Write a dispatcher:** a `name → function` dictionary; return `is_error` for an unknown tool name.
5. **Still validate the input** (authorization, ranges, paths). ⚠️ `strict` guarantees the schema, not *security*.
6. **Trim/summarize the output**; don't dump large output into the context as-is.
7. **Log:** which tool, which input, how long it took, whether it errored.

---

## 💻 5. Examples

- [`examples/single_tool.py`](examples/single_tool.py) — One tool, one round: see the `tool_use` → `tool_result` exchange with the naked eye.
- [`examples/parallel_and_errors.py`](examples/parallel_and_errors.py) — Parallel calls and error feedback with `is_error`.

---

## 🏋️ 6. Exercises

**🟢 E1 — Fix the description.** Reduce the description of the tool in `single_tool.py` to a single word (`"rate"`). Try different questions: when does the model misuse the tool / not use it at all? Then enrich the description again.

**🟡 E2 — Two similar tools.** Define `get_exchange_rate` (currency) and `get_gold_price` tools. For the question "How many dollars are 10 grams of gold today?", does it use both tools in the right order/in parallel? Test the effect of the "when not to use" part of the descriptions.

<details><summary>Hint</summary>
If the gold price is in GBP, converting to dollars requires the exchange rate; the model may call both tools in parallel. Make sure you return all the `tool_result`s in a single message.
</details>

**🔴 E3 — Tool output budget.** Write a `search_logs(pattern)` tool that greps a large log file. If the output exceeds 2,000 characters, return the first 50 matches + a "N matches total, try a narrower pattern" message. Why does this approach improve both cost and quality?

<details><summary>Discussion</summary>
Dumping thousands of lines into the context both burns tokens and drowns the important information in noise. Trimming + a guiding message makes the model narrow its search: the tool "trains" the model toward a better strategy. The Grep tool in Claude Code limits its results too.
</details>

---

## ✅ 7. Test yourself

1. Does Claude run a tool by itself?
2. When two parallel `tool_use`s arrive, how do you return the results?
3. What do you do when a tool errors?
4. If you only want JSON output, tool or structured output?

<details><summary>Answers</summary>

1. No (for client tools). It declares intent; you run it.
2. In a single `user` message, as two `tool_result` blocks, with matching `tool_use_id`s.
3. I return a descriptive error message with `is_error: true`; the model tries to correct it.
4. Structured output.
</details>

## 📌 Summary
- Tool = schema + description + your code. Claude asks, you run.
- A tool description is a prompt; tool design is interface design.
- All results in one message; errors via `is_error`; outputs trimmed.

➡️ Next: [Module 04 — Agent Loop](../04-agent-loop/)
