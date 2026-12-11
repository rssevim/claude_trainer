# Module 04 — Agent Loop

> **Level:** 🟡 Intermediate · **Time:** ~6 hours · **Prerequisite:** Module 03

## 🎯 Learning objectives
- Write the agent loop from scratch **without any framework**.
- Handle stop conditions (`end_turn`, `max_tokens`, `pause_turn`, `refusal`, turn limit, budget) correctly.
- Write the same agent with the SDK's **Tool Runner** and see the differences.
- Build a "verification loop" (the agent checking its own work).

---

## 🧠 1. Concept

Agent = **a model using tools in a loop.** It's that simple; the difficulty is in the details.

```
              ┌────────────────────────────────────────────┐
              ▼                                            │
   [context: system + history + tool results]              │
              │                                            │
        call Claude                                        │
              │                                            │
       stop_reason?                                        │
     ┌────────┼─────────────┬──────────────┐               │
 end_turn  tool_use     max_tokens     pause_turn          │
     │        │             │              │               │
   DONE    run the       warn/check     send back          │
           tools         budget         as-is ─────────────┤
              │                                            │
       append the tool_results ────────────────────────────┘
```

Anthropic's definition of an agent: **"LLMs using tools based on environmental feedback in a loop."** The key word is *feedback*: at every step the agent gets "ground truth" from the real world (tool results, test output, error messages) and proceeds based on it.

### 1.1 The 3 phases of an agent

Good agents, Claude Code included, follow this loop:
1. **Gather context** — read files, search, query.
2. **Take action** — write code, run commands, call tools.
3. **Verify** — run tests, check the output, repeat if needed.

The third phase is the one most often skipped and the one that adds the most value. **Give the agent a way to check its work** (tests, a linter, schema validation, a screenshot). An agent without a way to verify says "done" when it isn't.

### 1.2 Stop conditions

| Condition | Meaning | What to do |
|---|---|---|
| `stop_reason == "end_turn"` | The model thinks it's finished | Exit the loop |
| `stop_reason == "tool_use"` | It wants a tool | Run it, append the results, continue |
| `stop_reason == "max_tokens"` | The answer was cut off | Increase `max_tokens` / stream / split the task |
| `stop_reason == "pause_turn"` | A server tool took too long | Append the assistant content and resend as-is |
| `stop_reason == "refusal"` | Safety refusal | Tell the user, end the loop |
| **Turn limit** | Your safety net | E.g. stop at 25 turns, report the state |
| **Budget** | Token/cost limit | Track the total `usage` |

> ⚠️ The turn limit is a **seat belt**, not a quality tool. If the agent keeps hitting the limit, the problem isn't the limit; it's in the tools, the prompt, or the task definition.

### 1.3 Manual loop or Tool Runner?

| | Manual loop | Tool Runner (`client.beta.messages.tool_runner`) |
|---|---|---|
| Amount of code | More | Less (function → tool with `@beta_tool`) |
| Human approval (human-in-the-loop) | Easy | Approval logic has to be written inside the tool |
| Custom logging / conditional execution | Full control | Limited |
| Learning value | **High** — write this first | Speed in production |

---

## 📍 2. When is it an agent?

When you answer "yes" to the 4 questions in Module 00. Typical good uses: coding tasks (verifiable with tests), research (many sources, a path not known in advance), customer support (conversation + action + a clear success criterion).

## ⚖️ 3. Pitfalls

| Pitfall | Symptom | Fix |
|---|---|---|
| Infinite loop | Calling the same tool with the same input over and over | Turn limit; better error messages; repetition detection |
| Stopping too early | Says "I'm done" but there are no tests | Add the verification step to the instructions and tools |
| Context bloat | Quality drops after turn 15 | Trim tool output, compaction (Module 06) |
| Missing `tool_result` | API 400 | Always one result per `tool_use` |
| Appending only the text to the history | Thinking/tool blocks get lost | Append the whole `response.content` |
| Swallowing errors | The model doesn't know it failed | Report it with `is_error: true` |

---

## 🪜 4. Step by step: a robust agent loop

1. **Write the task and the success criterion into the system prompt.** What does "done" mean?
2. **Define the tools** (Module 03 principles). Add a **verification tool** (e.g. `run_tests`).
3. **Write the loop**: call → branch on `stop_reason`.
4. **Append the whole `response.content`** as the assistant message.
5. **Catch tool errors**, return them with `is_error`. ⚠️ Don't let an exception crash the loop.
6. **Add a turn limit + budget**; when a limit is exceeded, finish *by reporting the state*.
7. **Log every turn** (turn number, tool, input summary, duration, tokens). The only way to debug is to read the trace.
8. **Read the trace!** Reading every turn line by line on the first runs is the most productive method of agent development.

---

## 💻 5. Examples

| File | Content |
|---|---|
| [`examples/manual_loop.py`](examples/manual_loop.py) | A coding agent with file-system tools (in a sandbox folder): turn limit, budget, logging, a verification tool |
| [`examples/tool_runner.py`](examples/tool_runner.py) | The short version of the same idea with the SDK Tool Runner |

```bash
python modules/04-agent-loop/examples/manual_loop.py "write fizzbuzz.py and test that it works correctly for 1-15"
```

The agent can only read and write files inside `modules/04-agent-loop/examples/workspace/`.

> ⚠️ **This is not a sandbox.** The `run_python` tool runs the code the agent wrote with your user privileges; the path check only restricts the file tools. It's fine for local learning experiments, but with untrusted input or in production always run the agent inside a container/VM (Module 15).

---

## 🏋️ 6. Exercises

**🟢 E1 — Reading the trace.** Run `manual_loop.py` and read the log output. How many turns did it take? Which tools were called, in which order? Did the agent verify?

**🟡 E2 — Human approval.** Before running the `write_file` tool, ask `Do you approve? (y/n)` in the terminal. If the answer is `n`, return "User rejected: <reason>" with `is_error: True`. How does the agent adapt to this feedback?

<details><summary>Solution</summary>

```python
def run_with_approval(name, tool_input):
    if name == "write_file":
        print(f"\n[APPROVAL] {len(tool_input['content'])} characters will be written to {tool_input['path']}.")
        if input("Do you approve? (y/n) ").strip().lower() != "y":
            reason = input("Reason: ")
            return f"User rejected: {reason}", True
    return TOOL_FUNCTIONS[name](**tool_input), False
```
This is the simplest form of Claude Code's permission system. The agent usually reads the rejection and changes its approach.
</details>

**🟡 E3 — Repetition detector.** If the same tool was called with the same input in the last 3 turns, add the note "You've already made this call 3 times; try a different approach." to the tool result.

**🔴 E4 — Port it to the Tool Runner and compare.** Move the tools of `manual_loop.py` into `tool_runner.py` with `@beta_tool`. Write a short note comparing line count, ease of logging and the difficulty of adding approval. Which would you choose, and when?

---

## ✅ 7. Test yourself

1. What distinguishes an agent from a "workflow"?
2. What do you do when you get `pause_turn`?
3. Why isn't a turn limit a quality tool?
4. What are the 3 phases of an agent; which one is most often neglected?

<details><summary>Answers</summary>

1. The model itself decides the order and number of steps.
2. I append the assistant content to the history and resend the request as-is.
3. It only prevents runaway behavior; it doesn't fix why the agent got stuck.
4. Gather context → take action → verify. Verification.
</details>

## 📌 Summary
- Agent = a `while` loop + tools + branching on `stop_reason`.
- Give it a way to verify; read the trace; the turn limit and budget are a safety net.
- Write it by hand first, then use the Tool Runner / Agent SDK.

➡️ Next: [Module 05 — Workflow Patterns](../05-workflow-patterns/)
