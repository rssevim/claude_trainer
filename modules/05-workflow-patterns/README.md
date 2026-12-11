# Module 05 — Workflow Patterns (Try These Before an Agent)

> **Level:** 🟡 Intermediate · **Time:** ~5 hours · **Prerequisite:** Modules 02-04

## 🎯 Learning objectives
- Implement the 5 core workflow patterns from Anthropic's "Building Effective Agents" post.
- Pick the right pattern (or an agent) when you see a problem.
- Combine patterns and put a "gate" at each step.

---

## 🧠 1. Concept: The building block = the "augmented LLM"

At the core of every pattern is the **augmented LLM**: a single model call enhanced with tools, retrieval and memory. Workflows combine these building blocks along paths **determined by code**.

### Pattern 1 — Prompt chaining
```
Input → [LLM 1: draft] → (gate: check) → [LLM 2: edit] → [LLM 3: translate] → Output
```
When the task can be split into fixed, sequential subtasks. Accuracy goes up because each step is easier; latency goes up too.
**Example:** Write marketing copy → tone check → translate into Spanish.

### Pattern 2 — Routing
```
Input → [LLM: classify] ─┬→ refund flow     (dedicated prompt + tools)
                         ├→ technical flow
                         └→ general questions (cheap model)
```
When input types are clearly distinct and each type should be handled differently. Also **cost routing**: easy questions go to a small model.

### Pattern 3 — Parallelization
- **Sectioning:** run independent subtasks in parallel (e.g. review code separately for security, performance and readability).
- **Voting:** run the same task several times and combine the results (e.g. 3 independent "is this content inappropriate?" checks, majority decision).

### Pattern 4 — Orchestrator-workers
```
Task → [Orchestrator LLM: dynamically determine subtasks] → [Worker 1] [Worker 2] ... → [Synthesize]
```
When the **number and type of subtasks aren't known in advance** (e.g. "which files does this change affect?"). The difference from parallelization: the model, not the code, determines the subtasks. The foundation of multi-agent systems (Module 13).

### Pattern 5 — Evaluator-optimizer
```
[Generator LLM] → draft → [Evaluator LLM: score against criteria + feedback] ─┐
      ▲                                                                      │
      └──────────────────── if not good enough, retry with feedback ◀────────┘
```
When there are clear evaluation criteria and iteration brings measurable benefit (literary translation, complex search).

### And the agent
If the steps aren't known in advance, feedback can be obtained from the environment, and you can trust the model → agent (Module 04).

---

## 📍 2. Selection table

| Question | If yes |
|---|---|
| Is a single good prompt enough? | **Single call.** Stop here. |
| Are the steps fixed and sequential? | **Chaining** |
| Do input categories need different treatment? | **Routing** |
| Are there independent subtasks / do you need multiple opinions for confidence? | **Parallelization** |
| Should the model decide what the subtasks are? | **Orchestrator-workers** |
| Is iterative improvement against clear criteria possible? | **Evaluator-optimizer** |
| Is the path completely open-ended, with tool feedback? | **Agent** |

## ⚖️ 3. Advantages / pitfalls

- ✅ Workflows are **predictable, testable and cheap**. Debugging is easy: you see which step broke.
- ⚠️ **The framework trap:** Off-the-shelf frameworks make it easy to start but hide prompts and responses behind abstractions. Anthropic's advice: first write it in a few lines directly against the API; if you use a framework, know what's underneath.
- ⚠️ **Endless refinement** in evaluator-optimizer: set a maximum of N rounds; if the evaluator's criteria aren't clear, the loop oscillates pointlessly.
- ⚠️ In routing, **misclassification** breaks the whole flow: add an "unsure" category and a safe default flow.

---

## 🪜 4. Step by step: design a workflow

1. If a human did the task, what steps would they follow? Draw it on paper.
2. Define each step's **input and output** (preferably structured output).
3. Put **programmatic gates** between steps (e.g. "if the draft is longer than 300 words, go to the shorten step").
4. **Test each step separately.** ⚠️ An end-to-end test alone won't tell you which step is broken.
5. Cut costs: `effort: low` or Haiku on easy steps; Opus on hard steps.

---

## 💻 5. Example

[`examples/patterns.py`](examples/patterns.py) — minimal, working implementations of all 5 patterns:

```bash
python modules/05-workflow-patterns/examples/patterns.py chain
python modules/05-workflow-patterns/examples/patterns.py route
python modules/05-workflow-patterns/examples/patterns.py parallel
python modules/05-workflow-patterns/examples/patterns.py orchestrator
python modules/05-workflow-patterns/examples/patterns.py evaluator
```

---

## 🏋️ 6. Exercises

**🟢 E1 — Add a gate.** In the `chain` pattern, add a gate after the draft step that checks the word count in Python: if it exceeds 120 words the "shorten" step runs, otherwise it's skipped.

**🟡 E2 — Cost routing.** Change the `route` pattern so that questions in the "general" category are answered by `claude-haiku-5-5` and "technical" questions by `claude-opus-5-5`. Compare the total cost on 10 questions with the single-model version.

**🔴 E3 — Same problem, three architectures.** Solve the problem "read a GitHub README and turn the project's setup steps into a verified checklist" with (a) a single call, (b) chaining, (c) evaluator-optimizer. On 5 different READMEs, tabulate quality (1-5 with your own rubric), tokens and time. Which one won, and **why**?

<details><summary>Teacher's note</summary>
Most of the time the quality difference between (a) and (b) is small and the cost difference large. (c) only makes a clear difference when the evaluation criteria are clear. The real lesson of this exercise: **don't add complexity without measuring.**
</details>

---

## ✅ 7. Test yourself

1. The key difference between parallelization and orchestrator-workers?
2. Under what condition does evaluator-optimizer pay off?
3. The biggest risk of using a framework?

<details><summary>Answers</summary>

1. In parallelization the code determines the subtasks; in the orchestrator the model determines them dynamically.
2. When there are clear evaluation criteria and the feedback can genuinely improve the output.
3. It makes debugging harder by hiding prompts and responses, and encourages unnecessary complexity.
</details>

## 📌 Summary
- 5 patterns: chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer.
- Workflow = predictability; agent = flexibility. Don't move to an agent unless you need to.
- Test each step separately; put gates between steps.

➡️ Next: [Module 06 — Context Engineering](../06-context-engineering/)
