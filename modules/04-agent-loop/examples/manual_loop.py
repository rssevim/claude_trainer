"""Module 04 — An agent loop written from scratch, without a framework.

Features: sandbox folder, 4 tools (list/read/write/run_python), turn limit, token budget,
logging of every turn, tool errors reported via is_error.

Usage:
    python modules/04-agent-loop/examples/manual_loop.py "write fizzbuzz.py and test it"
"""
import os
import subprocess
import sys
import time
from pathlib import Path

import anthropic

MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")
MAX_TURNS = 25
MAX_TOTAL_TOKENS = 400_000
WORKSPACE = (Path(__file__).parent / "workspace").resolve()
WORKSPACE.mkdir(exist_ok=True)

client = anthropic.Anthropic()


# ---------------------------------------------------------------- tools
def safe_path(relative: str) -> Path:
    """The path can't leave the workspace (escaping with ../ is blocked)."""
    path = (WORKSPACE / relative).resolve()
    if not path.is_relative_to(WORKSPACE):
        raise ValueError(f"'{relative}' is outside the workspace. Use relative paths only.")
    return path


def list_files() -> str:
    files = [str(p.relative_to(WORKSPACE)) for p in WORKSPACE.rglob("*") if p.is_file()]
    return "\n".join(files) or "(workspace is empty)"


def read_file(path: str) -> str:
    p = safe_path(path)
    if not p.exists():
        raise FileNotFoundError(f"'{path}' doesn't exist. Look at the existing files with list_files first.")
    return p.read_text(encoding="utf-8")[:20_000]  # trim the output: context budget


def write_file(path: str, content: str) -> str:
    p = safe_path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return f"Wrote {path} ({len(content)} characters)."


def run_python(path: str) -> str:
    p = safe_path(path)
    result = subprocess.run([sys.executable, str(p)], cwd=WORKSPACE,
                            capture_output=True, text=True, timeout=30)
    output = f"exit_code={result.returncode}\nSTDOUT:\n{result.stdout[-4000:]}\nSTDERR:\n{result.stderr[-4000:]}"
    return output


TOOL_FUNCTIONS = {
    "list_files": list_files,
    "read_file": read_file,
    "write_file": write_file,
    "run_python": run_python,
}


def schema(properties: dict, required: list[str]) -> dict:
    return {"type": "object", "properties": properties, "required": required,
            "additionalProperties": False}


TOOLS = [
    {"name": "list_files", "description": "Lists all files in the workspace.",
     "input_schema": schema({}, []), "strict": True},
    {"name": "read_file", "description": "Returns the content of a file in the workspace (first 20,000 characters).",
     "input_schema": schema({"path": {"type": "string", "description": "Relative path, e.g. 'src/a.py'"}}, ["path"]),
     "strict": True},
    {"name": "write_file", "description": "Creates the file with the given content or overwrites it COMPLETELY.",
     "input_schema": schema({"path": {"type": "string"}, "content": {"type": "string"}}, ["path", "content"]),
     "strict": True},
    {"name": "run_python",
     "description": "Runs a Python file; returns the exit code, stdout and stderr. "
                    "Use it to VERIFY the code you wrote (e.g. a test file with asserts).",
     "input_schema": schema({"path": {"type": "string"}}, ["path"]), "strict": True},
]

SYSTEM = f"""You are a careful Python developer. You work only in the workspace, only with the tools provided.
Your method:
1. Gather context: look at the existing files if needed.
2. Act: write the code.
3. Verify: write a test file containing asserts and run it with run_python. Don't consider the job done until the test passes.
When you finish, report what you did and the test result in 3-5 sentences."""


# ---------------------------------------------------------------- loop
def run(task: str) -> None:
    messages = [{"role": "user", "content": task}]
    total_tokens = 0

    for turn in range(1, MAX_TURNS + 1):
        t0 = time.time()
        response = client.messages.create(
            model=MODEL, max_tokens=16000, system=SYSTEM, tools=TOOLS, messages=messages,
            output_config={"effort": "high"},
        )
        total_tokens += response.usage.input_tokens + response.usage.output_tokens
        print(f"\n[turn {turn}] stop={response.stop_reason} time={time.time() - t0:.1f}s total_tokens={total_tokens}")

        # Append ALL of the assistant's blocks to the history (thinking, text, tool_use).
        messages.append({"role": "assistant", "content": response.content})
        for b in response.content:
            if b.type == "text" and b.text.strip():
                print(f"  💬 {b.text.strip()[:300]}")

        if response.stop_reason == "end_turn":
            print("\n✅ The agent finished.")
            return
        if response.stop_reason == "refusal":
            print("\n⛔ The model declined the request.")
            return
        if response.stop_reason == "max_tokens":
            print("\n⚠️ The answer was cut off; shrink the task or increase max_tokens.")
            return
        if response.stop_reason == "pause_turn":
            continue  # assistant content appended; resend as-is

        # stop_reason == "tool_use"
        results = []
        for b in response.content:
            if b.type != "tool_use":
                continue
            summary = {k: (v[:60] + "…" if isinstance(v, str) and len(v) > 60 else v) for k, v in b.input.items()}
            print(f"  🔧 {b.name}({summary})")
            try:
                content = TOOL_FUNCTIONS[b.name](**b.input)
                results.append({"type": "tool_result", "tool_use_id": b.id, "content": content})
            except Exception as e:  # a tool error doesn't crash the loop; it's reported to the model
                print(f"     ❌ {e}")
                results.append({"type": "tool_result", "tool_use_id": b.id,
                                "content": f"Error: {e}", "is_error": True})
        messages.append({"role": "user", "content": results})  # ALL results in ONE message

        if total_tokens > MAX_TOTAL_TOKENS:
            print("\n💸 Token budget exceeded; stopping.")
            return

    print(f"\n⏱️ Reached the {MAX_TURNS}-turn limit. Inspect the trace: why couldn't the agent finish?")


if __name__ == "__main__":
    task = " ".join(sys.argv[1:]) or "Write fizzbuzz.py and test that it works correctly for 1-15."
    run(task)
