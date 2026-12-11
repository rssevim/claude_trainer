"""Module 04 — The same agent idea, with the SDK's Tool Runner (beta).

The Tool Runner runs the loop for you: tool call → run the function → append the result → repeat.
The tool schema is generated automatically from the function signature and docstring.
"""
import os
from pathlib import Path

import anthropic
from anthropic import beta_tool

MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")
WORKSPACE = (Path(__file__).parent / "workspace").resolve()
WORKSPACE.mkdir(exist_ok=True)
client = anthropic.Anthropic()


def _safe(path: str) -> Path:
    p = (WORKSPACE / path).resolve()
    if not p.is_relative_to(WORKSPACE):
        raise ValueError("Can't leave the workspace.")
    return p


@beta_tool
def read_file(path: str) -> str:
    """Returns the content of a file in the workspace.

    Args:
        path: File path relative to the workspace, e.g. 'notes.txt'.
    """
    p = _safe(path)
    return p.read_text(encoding="utf-8")[:20_000] if p.exists() else f"Error: '{path}' not found."


@beta_tool
def write_file(path: str, content: str) -> str:
    """Creates the file or overwrites it completely.

    Args:
        path: Relative file path.
        content: The new content of the file.
    """
    # With the Tool Runner, approval/permission checks happen INSIDE THE TOOL.
    p = _safe(path)
    p.write_text(content, encoding="utf-8")
    return f"Wrote {path}."


runner = client.beta.messages.tool_runner(
    model=MODEL,
    max_tokens=16000,
    tools=[read_file, write_file],
    messages=[{"role": "user", "content":
               "Write a haiku about agents to a file named haiku.txt, then read the file back to verify it."}],
)

for message in runner:  # each iteration is one assistant message
    for block in message.content:
        if block.type == "text":
            print("💬", block.text)
        elif block.type == "tool_use":
            print("🔧", block.name, block.input)
