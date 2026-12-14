# 🧾 Cheat Sheet

## Claude API (Python)

```python
import anthropic
client = anthropic.Anthropic()                      # ANTHROPIC_API_KEY or `ant auth login`

r = client.messages.create(
    model="claude-opus-5-5", max_tokens=16000,
    system="...", messages=[{"role": "user", "content": "..."}],
    thinking={"type": "adaptive"},                  # can't be disabled on Opus 5.5; tune it with effort
    output_config={"effort": "high"},               # low|medium(default)|high|xhigh|max
    cache_control={"type": "ephemeral"},            # automatic prompt caching
)
for b in r.content:                                 # a list of blocks!
    if b.type == "text": print(b.text)
r.stop_reason   # end_turn | tool_use | max_tokens | pause_turn | refusal
r.usage         # input_tokens, output_tokens, cache_read_input_tokens, cache_creation_input_tokens
```

| Task | Code |
|---|---|
| Streaming | `with client.messages.stream(...) as s: for t in s.text_stream: ...; m = s.get_final_message()` |
| Structured output | `client.messages.parse(..., output_format=PydanticModel).parsed_output` |
| Token counting | `client.messages.count_tokens(model=..., messages=...).input_tokens` |
| Tool runner | `@beta_tool` + `client.beta.messages.tool_runner(model=..., tools=[...], messages=...)` |
| Web search (server-side) | `tools=[{"type": "web_search_20260318", "name": "web_search"}]` |
| Error order | `RateLimitError` → `APIStatusError` → `APIConnectionError` (the SDK already retries twice) |

**Old patterns that return 400 on new models:** `budget_tokens`, `temperature/top_p/top_k`, assistant prefill, `tool_choice` any/tool (Opus 5.5, Sonnet 5.5), `thinking: disabled` (Opus 5.5, Sonnet 5.5), dated model IDs.

| Newer (Dec 2026) | Code |
|---|---|
| Refusal fallback | `client.beta.messages.create(..., betas=["server-side-fallback-2026-07-01"], fallbacks="default")` |
| Mid-conversation operator note | append `{"role": "system", "content": "..."}` to `messages` (keeps the cache) |
| Task budget | `output_config={"task_budget": {"type": "tokens", "total": 64000}}` + beta `task-budgets-2026-03-13` |
| Managed Agents | `client.beta.environments.create` → `client.beta.agents.create` (once) → `client.beta.sessions.create` (per run) → `sessions.events.stream/send` |

## Agent loop skeleton

```python
while turn < MAX:
    r = client.messages.create(..., tools=T, messages=M)
    M.append({"role": "assistant", "content": r.content})        # ALL blocks
    if r.stop_reason == "pause_turn": continue
    if r.stop_reason != "tool_use": break
    M.append({"role": "user", "content": [                        # ALL results in ONE message
        {"type": "tool_result", "tool_use_id": b.id, "content": run(b), "is_error": error}
        for b in r.content if b.type == "tool_use"]})
```

## Model selection (December 2026)

| Model | ID | $/1M (input/output) | Use for |
|---|---|---|---|
| Fable 5.2 | `claude-fable-5-2` | 8 / 40 | The hardest, longest-running work |
| Opus 5.5 | `claude-opus-5-5` | 4 / 20 | Default |
| Sonnet 5.5 | `claude-sonnet-5-5` | 2 / 10 | Everyday coding/agents |
| Haiku 5.5 | `claude-haiku-5-5` | 0.10 / 0.50 | Volume, sub-agent workers |

## Claude Code

| What | Where |
|---|---|
| Project instructions | `CLAUDE.md` (root), `~/.claude/CLAUDE.md` (personal) |
| Settings / permissions / hooks | `.claude/settings.json` (team), `.claude/settings.local.json` (personal) |
| Skill | `.claude/skills/<name>/SKILL.md` |
| Subagent | `.claude/agents/<name>.md` |
| MCP (project) | `.mcp.json` · `claude mcp add [--scope project] <name> -- <command>` |

| Command | Purpose |
|---|---|
| `/init` `/clear` `/compact` `/context` | generate CLAUDE.md · clear · compact · context breakdown |
| `/agents` `/hooks` `/mcp` `/permissions` | management screens |
| `Shift+Tab` | permission mode (including plan mode) |
| `claude -p "..." --output-format json` | headless / CI |
| `/goal <condition> or stop after N turns` | keep working until the condition holds (evaluator reads the transcript only) |
| `/loop [5m] <prompt>` | re-run a prompt on an interval while the session is open (expires after 30 days) |
| `/code-review [low…max] [target] [--fix]` | fresh-context review of your branch / a PR |
| `/rewind` · `/memory` · `/advisor opus` | checkpoint rollback · memory files · stronger advisor model |
| `claude --model sonnet --advisor opus` | cheap builder + strong advisor at decision points |
| `/plugin install <name>@claude-plugins-official` · `claude --plugin-dir ./p` | install a plugin · load one from source |
| `claude plugin validate ./p [--strict]` · `/reload-plugins` · `claude plugin details <name>` | check a plugin/marketplace · reload edits · inventory + always-on tokens (Module 19) |
| `claude plugin marketplace add <owner/repo#ref \| ./dir \| url>` · `claude plugin install <p>@<m> --scope project` | add a marketplace · install for the repo |
| `claude plugin init <name>` · `claude plugin eval .` | scaffold a plugin that loads every session · run plugin evals |
| `/install-github-app` | set up `anthropics/claude-code-action@v1` for the repo |
| `/btw <question>` · `/diff` · `claude agents` | side question · uncommitted changes pane · background sessions |

## Hook exit codes

| Code | Effect |
|---|---|
| 0 | Success; if stdout is JSON it is applied (for UserPromptSubmit/SessionStart, plain text = context) |
| 2 | Block (PreToolUse: the tool is blocked; Stop: Claude keeps going). stderr → Claude |
| other | Non-blocking error |

## Which extension?

| "…" | Use |
|---|---|
| Must be known in every session | CLAUDE.md |
| A procedure to load when needed | Skill |
| A side task in a clean context | Subagent |
| Always/never, deterministic | Hook / permission rule |
| Access to an external system | MCP |
| A shareable package | Plugin (+ marketplace, Module 19) |

## Loop exits (Module 17)

| Exit | Meaning |
|---|---|
| SUCCESS | the evidence says done (tests green, score ≥ threshold) |
| BUDGET | turns / tokens / dollars / time ran out |
| STALL | distance to goal didn't shrink for 2 rounds, or the same failure twice |
| ~~the model says it's done~~ | not an exit |

## Verification (Module 16)

Hard gate (tests/types/E2E) → soft gate (read-only verifier that tries to REJECT) → human gate (irreversible steps). Builder ≠ verifier. The change can't edit its own checks. Three failed rounds → re-plan.
