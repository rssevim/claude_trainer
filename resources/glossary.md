# 📖 Glossary

| Term | Description | Module |
|---|---|---|
| **ACI (Agent-Computer Interface)** | The interface through which the agent interacts with tools: tool names, descriptions, input/output formats. Good ACI = good agent. | 03, 12 |
| **Adaptive thinking** | The model deciding for itself how much to think depending on the question (`thinking: {type: "adaptive"}`). | 02 |
| **Agent** | An LLM system that charts its own path to a goal by using tools in a loop, guided by feedback from the environment. | 00, 04 |
| **Agent loop** | The call model → did it ask for a tool → run it → append the result → repeat cycle. | 04 |
| **Agent SDK (Claude Agent SDK)** | The package that exposes Claude Code's harness (tools, permissions, hooks, subagents) as a Python/TypeScript library. | 12 |
| **Autonomy level** | How far an agent runs without you (0 assist → 5 managed by exception); set by risk, reversibility and the verification you have. | 17 |
| **Batch API** | Asynchronous bulk requests; 50% discount. | 02, 15 |
| **Blast radius** | How expensive a mistake is to undo; the right variable for opening a gate (not the model's confidence). | 17 |
| **Cache hit rate** | The `cache_read_input_tokens` ratio; the measure of whether prompt caching is working. | 02, 06 |
| **CLAUDE.md** | The project instruction/knowledge file Claude Code loads in every session. | 07 |
| **Code node** | A graph node that is plain code (merge, dedupe, rank) because it has exactly one correct answer. | 17 |
| **Cognitive surrender / comprehension debt** | Accepting agent output without forming your own judgment / shipping code nobody understands. | 16, 17 |
| **Compaction** | When the context is close to full, summarizing the history and starting a new context with the summary. | 06 |
| **Context editing** | Clearing old tool results/thinking blocks on the server side (without summarizing). | 06 |
| **Context engineering** | The discipline of putting the right information, in the right amount, into the context at every step. | 06 |
| **Context rot** | The decline in the model's ability to use information correctly as the context grows. | 06 |
| **Context window** | The total number of tokens the model can see at once (Opus 5.5: 1M). | 00 |
| **Delegation prompt** | The task description the main agent gives a subagent/worker; critical because the worker can't see the main conversation. | 09, 13 |
| **Differential test** | Run the old and new system on the same inputs and diff the outputs; the old system is the oracle. | 16 |
| **Dynamic workflow** | A JavaScript script Claude writes that orchestrates many subagents; the plan lives in code. | 13, 17 |
| **Effort** | The setting for thinking depth and token spend: `low`…`max` (`output_config.effort`). | 02 |
| **Eval** | Running the system on a fixed set of cases with automatic scoring; the unit test of an LLM application. | 14 |
| **Fake edge** | An "and then" between two steps where no data actually crosses; pure waiting. | 17 |
| **Fan-out / fan-in** | Distributing work to parallel workers / collecting and synthesizing the results. | 13 |
| **Few-shot** | Steering behavior by giving a few examples in the prompt. | 01 |
| **`/goal`** | Claude Code command: a small model checks your condition after every turn; keeps going until met. | 17 |
| **Grader** | The component that scores output in an eval: code, LLM-as-judge, or a human. | 14 |
| **Graph engineering** | Designing the shape of the work: nodes (jobs), edges (dependencies), state, gates. | 17 |
| **Harness** | The system that turns a model into an agent: loop, tools, permissions, hooks, context, observability, budget. | 12 |
| **Hook** | Code that runs deterministically on Claude Code lifecycle events (PreToolUse, PostToolUse, Stop...). | 10 |
| **Human-in-the-loop** | Human approval before critical actions. | 04, 15 |
| **Just-in-time context** | Instead of loading information up front, the agent fetches it with tools when needed. | 06 |
| **Lethal trifecta** | Private data + untrusted content + external communication together = data exfiltration risk. | 15 |
| **LLM-as-judge** | One model evaluating another output against a rubric. | 14 |
| **Loop engineering** | Replacing yourself as the person who prompts the agent: trigger, goal, verification, memory, brakes. | 17 |
| **Managed Agents** | The API surface where Anthropic hosts the agent loop and a per-session sandbox (beta). | 12, 18 |
| **Outcome** | A Managed Agents kickoff (`user.define_outcome`) with a rubric; the harness grades each iteration and the agent revises until it passes. | 18 |
| **Vault** | Managed Agents credential store; secrets are substituted at egress so the sandbox only holds a placeholder. | 18 |
| **Refusal fallback** | Server-side `fallbacks` parameter: when a model declines on policy grounds, the API re-runs the request on a fallback model in the same call. | 02 |
| **Task budget** | `output_config.task_budget`: a token ceiling the model can see, so it paces an agentic loop and finishes gracefully. | 12 |
| **Default-FAIL contract** | Every feature starts as failing; a hook only lets the agent mark it passing after it has read evidence. | 12, 16 |
| **MCP (Model Context Protocol)** | An open protocol that connects tools and data sources to agents in a standard way. | 11 |
| **Orchestrator-workers** | An architecture where a lead agent dynamically splits the work and distributes it to workers. | 05, 13 |
| **Permission mode** | Approval behavior in Claude Code: default, acceptEdits, plan, auto, bypassPermissions. | 07 |
| **Plugin** | A unit for packaging and sharing skills, subagents, hooks, MCP/LSP servers and commands; components are namespaced `plugin:name`. | 07, 19 |
| **Plugin marketplace** | A catalog (`.claude-plugin/marketplace.json`) listing plugins and their sources; install id `plugin@marketplace`. | 19 |
| **`${CLAUDE_PLUGIN_ROOT}` / `${CLAUDE_PLUGIN_DATA}`** | The installed plugin's folder (replaced on update) / a persistent data folder that survives updates. | 19 |
| **Progressive disclosure** | Loading a skill's information layer by layer (name/description → body → extra files). | 08 |
| **Prompt caching** | Caching a repeated prefix (tools → system → messages); works by prefix matching. | 02 |
| **Prompt injection** | An attack that steers the model through instructions embedded in untrusted content. | 15 |
| **Property test** | A test that states an always-true property and lets a library generate inputs to break it. | 16 |
| **REVIEW.md** | Review-only rules for Code Review / `/code-review`, read from the default branch. | 16 |
| **Reward hacking** | The agent edits the check instead of the code; prevented by keeping checks out of its reach. | 16, 17 |
| **Skill** | An expertise package made of `SKILL.md` + supporting files, loaded when needed. | 08 |
| **Stall exit** | Stopping a loop when the distance to the goal stops shrinking (or the same failure repeats). | 17 |
| **stop_reason** | Why the response ended: end_turn, tool_use, max_tokens, pause_turn, refusal. | 02, 04 |
| **Structured outputs** | A guarantee that the output conforms to a JSON schema. | 02 |
| **Subagent** | A helper agent that runs in its own context and returns a summary to the main agent. | 09 |
| **Task contract** | Goal, scope, non-goals, permissions, "done when", evidence, escalation, budget — written before a run. | 17 |
| **Tool** | A function Claude can ask to call; schema + description + your code. | 03 |
| **Tool Runner** | A helper in the Anthropic SDK that runs the tool loop automatically (beta). | 04 |
| **Trace** | A turn-by-turn, tool-by-tool record of an agent run. | 12 |
| **verify skill** | A skill that boots the app and exercises the changed flow end to end before "done". | 16 |
| **Workflow** | A system where LLM calls are combined along paths predefined in code. | 05 |
