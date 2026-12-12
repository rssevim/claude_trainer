# 🌳 Decision Trees

## 1. Single call, workflow, or agent?

```
Can the task be solved with one good prompt? ──yes──▶ SINGLE CALL (+ structured output)
   │ no
Are the steps known in advance and fixed? ──yes──▶ WORKFLOW
   │                                         ├─ sequential steps → chaining
   │                                         ├─ different path per input type → routing
   │                                         ├─ independent subtasks / voting → parallelization
   │                                         └─ refinement against clear criteria → evaluator-optimizer
   │ no
Should the model decide the subtasks, but the job finishes in one pass? ──yes──▶ ORCHESTRATOR-WORKERS workflow
   │ no
Can you get feedback from the environment (tests, tool results) and are mistakes reversible?
   ├─ yes ──▶ AGENT
   └─ no ──▶ Human-approved workflow; not ready for an agent yet
```

## 2. Which agent infrastructure?

```
Are YOU having coding/file-system work done? ──yes──▶ CLAUDE CODE (CLI/IDE/web)
   │ no (it'll be embedded in your product/automation)
Do you want Anthropic to host the loop AND the sandbox? ──yes──▶ MANAGED AGENTS (Module 18)
   │ no (on your own infrastructure)
Do you need built-in tools like file/bash/web and Claude Code features? ──yes──▶ AGENT SDK
   │ no (only your own domain tools)
Do you need human approval, custom logging, conditional execution? ──yes──▶ MANUAL LOOP (Messages API)
   └─ no ──▶ TOOL RUNNER
```

## 3. Where does a piece of knowledge/rule go?

```
Does the model need to know this in EVERY session?
   ├─ yes, short and project-specific ──▶ CLAUDE.md
   └─ no ──▶ Is it a procedure needed for specific jobs? ──yes──▶ SKILL
                  │ no
                  Must it be applied without exception (security, formatting)? ──yes──▶ HOOK / permission rule
                  │ no
                  Is it data/actions of an external system? ──yes──▶ MCP server
                  │ no
                  Is it a reading-heavy side task where a summary is enough? ──yes──▶ SUBAGENT
```

## 4. The agent is performing badly — diagnosis

```
Did you read the trace? ──no──▶ READ THE TRACE FIRST.
   │ yes
Picking the wrong tool? ──▶ Clarify tool descriptions; merge/split overlapping tools
Right tool, wrong input? ──▶ Schema + strict + description with examples + a guiding error message
Trying the same thing over and over? ──▶ Error message is insufficient; add a repetition detector
Says "done" too early? ──▶ A verification tool + a clear definition of "done" + a Stop hook
Quality drops as turns go on? ──▶ Context: trim output, masking, compaction, subagents
Over-applies instructions / oddly rigid? ──▶ Tone down the ALL-CAPS emphasis and the pile of rules in the prompt
Expensive/slow? ──▶ Cache hit rate, effort, model, tool output size
Everything looks fine but you're not sure? ──▶ WRITE AN EVAL (Module 14)
```

## 5. Which layer is broken? (Module 17)

```
Did the check (tests/verify) even run? ──no──▶ HARNESS/LOOP: add a gate first. No prompt edit helps.
   │ yes
Misread the ask? ─────────────────────────▶ PROMPT: rewrite, add one example
Fluent but wrong / doesn't know the code? ▶ CONTEXT: the right file/rule, less noise
Says done without proof / forgets? ───────▶ HARNESS: evidence gate, state file, permissions outside the model
Never finishes / repeats itself? ─────────▶ LOOP: verifiable goal + stall exit + memory
Agents collide / duplicate work? ─────────▶ GRAPH: design the split, ownership and joins
```

## 6. Loop, graph, or neither? (Module 17)

```
Can a single well-harnessed session finish it without you? ──no──▶ Fix the harness/verification first (Modules 12, 16)
   │ yes
Does it repeat or need to run while you're away? ──no──▶ Just run it (maybe with /goal)
   │ yes
Do all four hold: repeats · different inputs need different handling · builder ≠ approver · independent subtasks?
   ├── no ──▶ LOOP (/loop, cloud scheduled task) with success/budget/stall exits
   └── yes ─▶ GRAPH (subagents or a dynamic workflow); human on the one irreversible step
```
