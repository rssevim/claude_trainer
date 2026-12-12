# Module 06 — Context Engineering

> **Level:** 🟡 Intermediate → 🔴 Advanced · **Time:** ~5 hours · **Prerequisite:** Module 04

## 🎯 Learning objectives
- Manage context as a **limited attention budget**.
- Provide information at the "right altitude" for the system prompt, tools, examples and history.
- Apply three techniques for long tasks: **compaction**, **structured note-taking (memory)**, **sub-agents**.
- Set up a just-in-time information retrieval strategy.

---

## 🧠 1. Concept: From prompt engineering to context engineering

Prompt engineering is the question "how do I write a good instruction?". **Context engineering** is a broader question: *"Which tokens should be in the context at each step for the model to show the desired behavior?"*

As agents run in a loop, the context keeps growing: tool results, file contents, intermediate thoughts. The bigger the context:
- the weaker the model's ability to find the relevant information (**context rot**),
- the higher the cost and latency.

> **Principle:** Find the **smallest set of high-signal tokens** that makes the desired outcome most likely.

### 1.1 The components of context and the principle for each

| Component | Principle | Bad example | Good example |
|---|---|---|---|
| **System prompt** | "The right altitude": neither overly rigid if-else rules nor vague generalities | A 40-item "if X then do Y" list | Role + purpose + priorities + a few concrete guidelines, split into sections |
| **Tools** | Few, non-overlapping, clear; a human engineer should be able to pick which tool to use without hesitation | 3 different "search" tools | 6-8 tools, each with a clear purpose |
| **Examples** | Not a list of edge cases, but a few diverse, canonical examples | 30 rules + 30 examples | 3 well-chosen examples |
| **History / tool results** | Clean out old, no-longer-useful outputs | A 10K-line log sitting there for 50 turns | "search_logs returned 342 matches (cleared)" |

### 1.2 Just-in-time information

Instead of loading everything into the context up front, give the agent **lightweight references** (file paths, queries, URLs) and **tools** to open them. This is how Claude Code works: it doesn't load the whole repo; it looks when needed with `glob`, `grep`, `read`. People don't memorize the whole library either; they use the file system and search.

- ✅ The context stays small and focused; the information is always current.
- ⚠️ Slower (discovery at runtime). Fix: **hybrid** — give critical, fixed information up front (e.g. CLAUDE.md), leave the rest to discovery.

### 1.3 Three techniques for long tasks

**(a) Compaction:** When the context is close to full, summarize the conversation and start a new context with that summary. Important: keep decisions, unresolved bugs and implementation details; throw away unnecessary tool output.
- In the Claude API, **server-side compaction** (beta, `compact-2026-01-12`) does this automatically. ⚠️ Critical rule: append the **whole** `response.content` back every turn; if you append only the text, the compaction state is lost.
- The lightest compaction: **clearing old tool results** (context editing, `clear_tool_uses_20250919`).

**(b) Structured note-taking (agentic memory):** The agent keeps persistent notes outside the context (`NOTES.md`, `progress.json`, a to-do list) and reads them when needed. Claude Code's to-do list is an example of this. In the API, the **memory tool** (`memory_20250818`) lets you manage a `/memories` directory through file operations.

**(c) Sub-agent architectures:** The main agent holds the high-level plan; it hands deep research to sub-agents with **clean contexts**. A sub-agent may spend tens of thousands of tokens and return a **dense summary** of 1-2 thousand tokens to the main agent. (Modules 09 and 13.)

| Technique | Best for |
|---|---|
| Compaction | Tasks needing long, continuous interaction (long chats, large refactors) |
| Note-taking | Iterative work with clear milestones, continuity across sessions |
| Sub-agent | Complex research/analysis that needs parallel exploration |

### 1.4 The relationship with prompt caching

Context engineering and caching affect each other: editing the history (deleting old results) **changes the prefix and breaks the cache**. The design balance:
- Fixed parts (tools, system) go first and don't change.
- Clean/compact the history **in batches at certain thresholds**, not every turn.
- For instructions that change from turn to turn, don't edit the system prompt; on supported models add a **mid-conversation `system` message** (preserves the prefix).

---

### 1.5 API tools that make this measurable (December 2026)

- **Mid-conversation system messages:** append `{"role": "system", "content": "..."}` to `messages` to inject an operator instruction (a mode switch, new state) **without editing the top-level `system`**, so the cached prefix survives. It must follow a user message and can't be `messages[0]`; unsupported models return 400.
- **Cache diagnostics:** send `diagnostics={"previous_message_id": <previous response id>}` on each turn and read `response.diagnostics` to see *why* a cache read missed. It turns "the cache is cold, no idea why" into a concrete answer.
- **Compaction pitfall:** with server-side compaction (`compact-2026-01-12` beta), append the whole `response.content` to history, not just the text. The `compaction` block is what replaces the old history on the next request; dropping it silently loses the compaction state.
- **Memory tool:** `{"type": "memory_20250818", "name": "memory"}` gives the model a file-like memory directory that *you* store. It's the API-level version of the `NOTES.md` pattern above.
- **Message threads (beta):** with a `thread` field the API keeps the conversation for a short time, so later requests send only the new messages. Smaller requests and faster first token in long loops, at the same price. Keep your own copy: threads are best-effort.

Go deeper: [context engineering tools cookbook](https://github.com/anthropics/claude-cookbooks/blob/main/tool_use/context_engineering/context_engineering_tools.ipynb) (memory, compaction, tool clearing side by side) · [session memory compaction](https://github.com/anthropics/claude-cookbooks/blob/main/misc/session_memory_compaction.ipynb).

## 📍 2. When does it matter?

- When the agent runs for 10+ turns.
- When tools return large outputs (logs, files, web pages).
- When the task doesn't fit in one session (work lasting hours/days).
- When quality drops as turns go on (the classic context rot symptom).

## ⚖️ 3. Pitfalls

| Pitfall | Result | Fix |
|---|---|---|
| "There's 1M context, let me put everything in" | Expensive, slow, scattered attention | Just-in-time + summaries |
| Aggressive compaction | Critical detail gets lost (e.g. the cause of a bug) | First maximize *recall* in the summary prompt, then improve *brevity* |
| Editing the history every turn | The cache keeps breaking, cost explodes | Threshold-based batch cleanup |
| Keeping a notes file but not reading it | Note-taking is useless | In the system prompt: "read NOTES.md at the start of every session" |

---

## 🪜 4. Step by step: audit an agent's context

1. **Measure:** Log `usage.input_tokens` each turn; plot it (or just list it). Is it linear, or exploding?
2. **Break down the distribution:** How much of the context is system, tool definitions, tool results, conversation? Measure piece by piece with `count_tokens`.
3. **Shrink the biggest item:** It's usually tool results → trim, paginate, add a summary mode.
4. **Clear old results** (context editing or your own "masking" function).
5. **For long tasks, add a notes file** and tell the agent to use it.
6. **Check the cache hit rate:** `cache_read_input_tokens` / total input ratio.
7. ⚠️ Re-measure quality after every change; shrinking the context sometimes throws out needed information too.

---

## 💻 5. Examples

- [`examples/context_audit.py`](examples/context_audit.py) — Measures context components with `count_tokens`; shows a function that masks old tool results and manual summary-based compaction.
- [`examples/context_editing_api.py`](examples/context_editing_api.py) — Clearing old tool results on the server side with the API's context editing feature.

---

## 🏋️ 6. Exercises

**🟢 E1 — Measure.** Add an `input_tokens` log for every turn to `manual_loop.py` from Module 04. Give it a 10+ turn task and plot the growth curve.

**🟡 E2 — Masking.** Integrate the `mask_old_results` function from `context_audit.py` into `manual_loop.py`: replace the contents of all `tool_result`s except the last 3 turns with "[old tool output cleared: N characters]". How did the token curve and task success change?

<details><summary>Hint</summary>
Do the masking in batches, e.g. every 5 turns, not every turn; otherwise you break the cache every turn. This is a trade-off: masking frequency ↔ cache hit rate.
</details>

**🔴 E3 — Memory across sessions.** Add `read_notes()` and `add_note(text)` tools to `manual_loop.py` (`workspace/NOTES.md`). Deliberately cut off a big task (e.g. "write a 5-function library, test each one") at 8 turns; show that on the second run the agent continues from where it left off using the notes.

---

## ✅ 7. Test yourself

1. What is context rot?
2. The advantage and disadvantage of the just-in-time approach?
3. When compacting, what should you keep and what should you throw away?
4. Why does editing the history affect the cache?

<details><summary>Answers</summary>

1. The decline in the model's ability to correctly recall/use the information in the context as it grows.
2. Advantage: small, focused, current context. Disadvantage: discovery takes time; with bad tools the agent can get lost.
3. Keep: decisions, open issues, implementation details, recent actions. Throw away: unnecessary/old tool output, repetitions.
4. The cache is a prefix match; changing the prefix invalidates the cache after it.
</details>

## 📌 Summary
- Context is a limited attention budget; aim for the smallest high-signal set.
- Just-in-time + hybrid loading; trim large tool outputs.
- Long jobs: compaction, note-taking, sub-agents.
- Context edits affect the cache; make them threshold-based.

➡️ Next: [Module 07 — Claude Code Basics](../07-claude-code-basics/)
