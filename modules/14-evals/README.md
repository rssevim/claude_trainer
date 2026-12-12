# Module 14 — Evals (Evaluation)

> **Level:** 🔴 Expert · **Time:** ~6 hours · **Prerequisite:** Modules 01-05, 12

## 🎯 Learning objectives
- Define a **measurable success criterion** instead of "I think it got better".
- Build an eval set (from real data, with edge cases).
- Use the three grader types (code, LLM-as-judge, human) in the right places.
- Evaluate agents on both **outcome** and **process** (trajectory).
- Use evals as a regression gate (CI).

---

## 🧠 1. Concept: Eval = the unit test of an LLM application

LLM output is probabilistic, and prompt/model/harness changes can break **unexpected places**. An eval is a setup that runs your system on a fixed set of inputs and **automatically scores** the outputs.

```
cases.jsonl ──▶ [system: prompt v2 / model X / harness Y] ──▶ outputs ──▶ [graders] ──▶ score + error report
                                                                                │
                                                     compare with v1: improvement or regression?
```

### 1.1 A good success criterion: SMART-ish
- **Specific:** Not "a good summary" but "the summary doesn't exceed 3 sentences, contains the customer's request, contains no made-up information".
- **Measurable:** Accuracy %, F1, rubric score, pass/fail rate.
- **Achievable and relevant:** Tied to a business goal (e.g. the cost of a misrouted support ticket).

### 1.2 Grader types

| Type | How | Speed/cost | When | Watch out |
|---|---|---|---|---|
| **Code-based** | Exact match, regex, JSON schema, running tests, numeric tolerance | Fast, cheap, deterministic | Classification, extraction, code generation (tests!) | Can miss correct answers that can be phrased flexibly |
| **LLM-as-judge** | Another model call scores with a rubric | Medium | Tone, helpfulness, summary quality, reasoning | The rubric must be clear; reasoning first, then the verdict; **calibrate** against human labels |
| **Human** | An expert evaluates | Slow, expensive | Calibration, high-risk domains, vague criteria | Doesn't scale; use sampling |

**Rule:** A code-based grader wherever possible. Use LLM-as-judge only for dimensions that can't be measured with code, and calibrate it.

### 1.3 Why are agent evals harder?
- The same goal can be reached by **different paths** → instead of step-by-step comparison, mostly measure the **end state**: "do the tests pass?", "is the record in the DB correct?", "does the file exist?".
- **Process metrics** matter too: number of turns, tokens, use of forbidden tools, unnecessary tool calls, time.
- Probabilistic → run each case **multiple times** (e.g. 3-5) and report a success rate (pass@k / pass^k).
- The environment must be **isolated and resettable** (every attempt on a clean copy).

### 1.4 How do you build an eval set?
1. **Start from real data:** Production logs, support tickets, real user questions (anonymize them).
2. **Add edge cases:** empty input, very long input, input that fits two categories, irrelevant questions, injection attempts, typos.
3. **Collect failure cases:** Every case that broke in production gets added to the eval set (regression protection).
4. **Start small:** 20-50 good cases are worth more than 1,000 bad ones. Expand as you grow.
5. **Split:** Separate the cases you use while improving the prompt (development) from the cases you measure the final score on (test); otherwise you "memorize" the eval.

---

### 1.5 Worked examples from Anthropic's repos

- **Evaluating tools:** the [tool evaluation cookbook](https://github.com/anthropics/claude-cookbooks/blob/main/tool_evaluation/tool_evaluation.ipynb) runs an agent over tasks and scores whether it picked and used the tools correctly (pairs with Module 03).
- **Evaluating skills:** `skill-creator` in [anthropics/skills](https://github.com/anthropics/skills) runs a skill against test prompts, shows results in an eval viewer and iterates the skill from the feedback. [k12-teacher-skills](https://github.com/anthropics/k12-teacher-skills) publishes the rubrics it uses to grade its skills.
- **Evaluating an architecture change:** [single-agent-loop-kit](https://github.com/anthropics/single-agent-loop-kit) scores every refactor step on the same eval before and after, and starts with a free "smoke" run on a fake model to prove the harness works before spending tokens.
- **Choosing a model with data:** the `rightmodel` workshop in [cwc-workshops](https://github.com/anthropics/cwc-workshops) sweeps one eval across models and effort levels to find quality-per-dollar.
- **Agents that grade themselves (Managed Agents):** *Outcomes* let a session iterate against your rubric until it passes ([cookbook](https://github.com/anthropics/claude-cookbooks/blob/main/managed_agents/CMA_verify_with_outcome_grader.ipynb), Module 18).

## 📍 2. When to eval?

**Always, but at the right scale.** In a prototype, 10 cases + reading by eye; on the way to a product, 50+ cases + automatic graders + CI; in production, continuous monitoring + adding failure cases.

Decisions that can't be made without evals: changing the model (Opus → Sonnet?), lowering effort, simplifying the prompt, tearing out harness cruft, adding/removing tools.

## ⚖️ 3. Pitfalls

| Pitfall | Result | Fix |
|---|---|---|
| Deciding by "vibe check" | Breaking one thing while fixing another | Run the whole set on every change |
| Only easy cases | 98% score, a disaster in production | Edge cases + real failures |
| An uncalibrated judge | The judge and humans disagree | Label 20-30 cases with a human, measure agreement |
| A single run | Mistaking noise for improvement | Multiple attempts per case, confidence intervals |
| Overfitting to the eval | Perfect on the dev set, mediocre on the test set | A dev/test split |
| Judge = a model with the same prompt | Can't see its own mistakes | A separate rubric, mandatory reasoning, a different perspective if possible |

---

## 🪜 4. Step by step

1. Write the success criteria (each will become a grader).
2. Create `cases.jsonl`: `input`, `expected` (+ optional `tags`: "edge", "injection"...).
3. Wrap the system as a function: `system(input) -> output`. ⚠️ The eval code must call the production code **as-is**.
4. Write the graders: code first, then LLM-judge if needed (structured output: `reasoning`, `score`, `passed`).
5. Run it, report the scores and the **failed cases**. Reading the failed examples matters as much as the numbers.
6. Compare v1 with v2; accept only meaningful improvement.
7. Hook it into CI: if the score drops below the threshold, block the merge.
8. Measure and record the cost: an eval spends money on every run.

---

## 💻 5. Examples

| File | Content |
|---|---|
| [`examples/cases.jsonl`](examples/cases.jsonl) | 16 cases for support ticket classification (including edge cases and injection) |
| [`examples/eval_runner.py`](examples/eval_runner.py) | An eval runner comparing two prompt versions: code grader (category, urgency) + LLM-judge (summary quality) + multiple attempts + a report |

```bash
python modules/14-evals/examples/eval_runner.py --version v1 --attempts 1
python modules/14-evals/examples/eval_runner.py --version v2 --attempts 3
```

---

## 🏋️ 6. Exercises

**🟢 E1 — Add cases.** Add 5 new edge cases to `cases.jsonl` (e.g. an email written in two languages, only emoji, a very long email). Which version is more robust?

**🟡 E2 — Judge calibration.** Score the summaries of 10 cases yourself from 1-5. Compare with the LLM-judge scores (agreement rate, mean difference). If agreement is low, clarify the rubric and measure again.

**🟡 E3 — The model/effort decision.** Run the eval with `CLAUDE_MODEL=claude-haiku-5-5` and different `effort` values. Produce an accuracy / cost / latency table and write a recommendation. This is the application of the "start strong, move down while measuring" principle from Module 00.

**🔴 E4 — An agent eval.** Write a 5-task eval for `mini_harness.py` from Module 12. For each task: a clean copy of the workspace, a task prompt, an **end-state check** (e.g. does `pytest` pass, does the file exist) and process metrics (turns, tokens, number of tool errors). Run each task 3 times; report pass@1 and the average cost.

---

## ✅ 7. Test yourself

1. When is a code-based grader preferred?
2. How do you make LLM-as-judge reliable?
3. Why is the end state measured in agent evals instead of a step-by-step comparison?
4. How do you avoid "overfitting" to the eval set?

<details><summary>Answers</summary>

1. In every case where the correct answer can be checked programmatically (classification, schemas, tests).
2. A clear rubric, reasoning first and then the verdict, structured output, calibration against human labels.
3. Agents can reach the same goal by different valid paths; what matters is the correctness of the outcome (process metrics are tracked separately).
4. By separating development and test cases; using the test set only for the final measurement.
</details>

## 📌 Summary
- Eval = the unit test of an LLM system; no improvement without measurement.
- Code grader > calibrated LLM-judge > human (sampling).
- For agents: end state + process metrics + multiple attempts.
- Production failures go into the eval set; the eval goes into CI.

➡️ Next: [Module 15 — Security and Production](../15-security-and-production/)
