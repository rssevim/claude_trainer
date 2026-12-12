"""Module 18 — Managed Agents: agent (once) → environment (once) → session (every run).

What this script does:
  1. Creates (or reuses) an environment: the sandbox template the agent's container is built from.
  2. Creates (or reuses) a versioned agent: model + system prompt + tools.
  3. Starts a session, kicks it off with an OUTCOME (a rubric the harness grades against),
     streams events, and answers paused tool calls with a simple rule.

Run:   pip install anthropic   ·   export ANTHROPIC_API_KEY=...
       python managed_agent_quickstart.py
Re-run: the IDs are cached in .agent_ids.json, so the agent and environment are created only once
        (in production, keep them as version-controlled files and sync with `ant apply`).

⚠️ Beta API (December 2026). Shapes change; check the docs before reusing this:
   https://platform.claude.com/docs (Managed Agents) and the claude-api skill in anthropics/skills.
"""
import json
from pathlib import Path

import anthropic

client = anthropic.Anthropic()
IDS = Path(__file__).with_name(".agent_ids.json")
ids = json.loads(IDS.read_text()) if IDS.exists() else {}

# --- 1. Environment (control plane: create once) ---
if "environment_id" not in ids:
    env = client.beta.environments.create(
        name="module18-env",
        config={"type": "cloud", "networking": {"type": "limited", "allow_package_managers": True}},
    )
    ids["environment_id"] = env.id

# --- 2. Agent (control plane: create once, versioned) ---
if "agent_id" not in ids:
    agent = client.beta.agents.create(
        name="Module 18 report writer",
        model="claude-opus-5-5",
        system="You write small, correct Python utilities and prove they work by running them.",
        tools=[{
            "type": "agent_toolset_20260401",  # bash, file ops, code execution in the container
            "default_config": {"enabled": True, "permission_policy": {"type": "auto"}},
            "configs": [  # the web isn't needed for this job: keep it off
                {"name": "web_fetch", "enabled": False},
                {"name": "web_search", "enabled": False},
            ],
        }],
    )
    ids["agent_id"], ids["agent_version"] = agent.id, agent.version

IDS.write_text(json.dumps(ids, indent=2))

# --- 3. Session (data plane: one per run) ---
session = client.beta.sessions.create(
    agent={"type": "agent", "id": ids["agent_id"], "version": ids["agent_version"]},
    environment_id=ids["environment_id"],
    title="Module 18 quickstart",
)
print("Session:", session.id)

RUBRIC = """- /mnt/session/outputs/roman.py defines to_roman(n) and from_roman(s)
- from_roman(to_roman(n)) == n for every n in 1..3999, checked by a script that was actually run
- to_roman raises ValueError outside 1..3999
- /mnt/session/outputs/REPORT.md shows the command that was run and its output
"""


def approve(event) -> bool:
    """Your policy for calls the server paused on. Unattended → deny anything unexpected."""
    return False


# Stream-first: open the stream, THEN send the kickoff, so no event is missed.
with client.beta.sessions.events.stream(session_id=session.id) as stream:
    client.beta.sessions.events.send(
        session_id=session.id,
        events=[{
            "type": "user.define_outcome",  # one checkable deliverable → an outcome, not a chat message
            "description": "Write roman.py (to_roman/from_roman) and prove the round trip works",
            "rubric": {"type": "text", "content": RUBRIC},
            "max_iterations": 3,
        }],
    )
    for event in stream:
        if event.type == "agent.message":
            for block in event.content:
                if block.type == "text":
                    print(block.text, end="", flush=True)
        elif event.type in ("agent.tool_use", "agent.mcp_tool_use") and event.evaluated_permission == "ask":
            client.beta.sessions.events.send(
                session_id=session.id,
                events=[{"type": "user.tool_confirmation", "tool_use_id": event.id,
                         "result": "allow" if approve(event) else "deny"}],
            )
        elif event.type == "session.status_idle":
            if event.stop_reason.type != "requires_action":  # requires_action = waiting on you
                break
        elif event.type == "session.status_terminated":
            break

print(f"\nTrace: https://platform.claude.com/workspaces/default/sessions/{session.id}")
