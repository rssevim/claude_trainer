"""Module 12 — Claude Agent SDK: using Claude Code's harness as a library.

The ready-made equivalent of everything we wrote by hand in the mini harness:
  tools        → built-in Read/Glob/Grep/Edit/Bash + a custom tool via @tool (in-process MCP)
  permissions  → allowed_tools, disallowed_tools, permission_mode
  hooks        → hooks={"PreToolUse": [HookMatcher(...)]}
  sub-agents   → agents={"name": AgentDefinition(...)}
  budget       → max_turns, max_budget_usd

Install: pip install claude-agent-sdk   ·   Credentials: ANTHROPIC_API_KEY
Run: python agent_sdk_example.py
"""
import asyncio
from datetime import date
from pathlib import Path

from claude_agent_sdk import (
    AgentDefinition,
    AssistantMessage,
    ClaudeAgentOptions,
    HookMatcher,
    ResultMessage,
    TextBlock,
    ToolUseBlock,
    create_sdk_mcp_server,
    query,
    tool,
)

WORKSPACE = Path(__file__).parent / "workspace"
WORKSPACE.mkdir(exist_ok=True)


# --- Custom tool: as an in-process MCP server ---
@tool("todays_date", "Returns today's date in YYYY-MM-DD format.", {})
async def todays_date(args: dict) -> dict:
    return {"content": [{"type": "text", "text": date.today().isoformat()}]}


helper_server = create_sdk_mcp_server(name="helper", tools=[todays_date])


# --- PreToolUse hook: only python and pytest in Bash ---
async def bash_guard(hook_input, tool_use_id, context):
    command = hook_input["tool_input"].get("command", "")
    if not command.startswith(("python", "pytest")):
        return {"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": "This agent can only run python/pytest commands.",
        }}
    return {}


options = ClaudeAgentOptions(
    cwd=str(WORKSPACE),
    system_prompt=("You are a meticulous Python developer. After writing code, always verify it by testing. "
                   "After a change, get feedback from the 'reviewer' sub-agent."),
    allowed_tools=["Read", "Glob", "Grep", "Edit", "Write", "Bash", "mcp__helper__todays_date"],
    permission_mode="acceptEdits",
    mcp_servers={"helper": helper_server},
    hooks={"PreToolUse": [HookMatcher(matcher="Bash", hooks=[bash_guard])]},
    agents={
        "reviewer": AgentDefinition(
            description="Reviews the written code for bugs and missing tests. Use it after code has been written.",
            prompt="You are a senior code reviewer. Only read, and return a list of at most 5 findings.",
            tools=["Read", "Glob", "Grep"],
            model="sonnet",
        )
    },
    max_turns=30,
    max_budget_usd=2.0,
)


async def main() -> None:
    task = ("Find out today's date with the tool, and in date_tools.py write a days_between(a: str, b: str) "
            "function that computes the number of days between two dates. Write a pytest test in test_dates.py and run it.")
    async for message in query(prompt=task, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print("💬", block.text[:400])
                elif isinstance(block, ToolUseBlock):
                    print("🔧", block.name)
        elif isinstance(message, ResultMessage):
            print(f"\n■ Result: {message.subtype}  cost=${message.total_cost_usd}  turns={message.num_turns}")


if __name__ == "__main__":
    asyncio.run(main())
