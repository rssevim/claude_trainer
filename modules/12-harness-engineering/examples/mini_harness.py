"""Module 12 — Mini harness: rebuilding Claude Code's skeleton in 250 lines.

Adds the 7 responsibilities of a harness on top of the loop from Module 04:
  1. Loop           → Harness.run()
  2. Tool registry  → the @harness.tool(permission=...) decorator, schema generated automatically
  3. Permissions    → "auto" | "approval" | "forbidden" + rule functions
  4. Hooks          → pre_hooks (PreToolUse-like) and post_hooks (PostToolUse-like) Python functions
  5. Context        → masking old tool outputs once a threshold is exceeded + a progress file
  6. Observability  → every event written to a JSONL file
  7. Budget         → turn, token and time limits

Usage:
    python mini_harness.py "write a calc.py module in the workspace: add/multiply functions + tests"
"""
from __future__ import annotations

import inspect
import json
import os
import subprocess
import sys
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Literal

import anthropic

MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")
Permission = Literal["auto", "approval", "forbidden"]


# =============================================================== building blocks
@dataclass
class Tool:
    name: str
    function: Callable[..., str]
    description: str
    schema: dict
    permission: Permission = "auto"


@dataclass
class Budget:
    max_turns: int = 30
    max_tokens: int = 600_000
    max_seconds: int = 900


@dataclass
class Harness:
    system: str
    workspace: Path
    budget: Budget = field(default_factory=Budget)
    masking_threshold: int = 120_000          # mask old outputs once input tokens exceed this
    approval_function: Callable[[str, dict], tuple[bool, str]] | None = None
    tools: dict[str, Tool] = field(default_factory=dict)
    pre_hooks: list[Callable[[str, dict], str | None]] = field(default_factory=list)   # returning a str BLOCKS
    post_hooks: list[Callable[[str, dict, str], str | None]] = field(default_factory=list)  # returning a str is APPENDED to the result

    def __post_init__(self) -> None:
        self.client = anthropic.Anthropic()
        self.workspace.mkdir(parents=True, exist_ok=True)
        self.session = uuid.uuid4().hex[:8]
        self.trace_file = self.workspace / f".trace-{self.session}.jsonl"

    # ----------------------------------------------------------- 2. tool registry
    def tool(self, permission: Permission = "auto"):
        """Turns a function into a tool. Docstring → description, type hints → JSON Schema."""
        type_map = {str: "string", int: "integer", float: "number", bool: "boolean"}

        def wrap(fn: Callable[..., str]) -> Callable[..., str]:
            signature = inspect.signature(fn)
            properties = {name: {"type": type_map.get(p.annotation, "string")} for name, p in signature.parameters.items()}
            required = [name for name, p in signature.parameters.items() if p.default is inspect.Parameter.empty]
            schema = {"type": "object", "properties": properties, "required": required, "additionalProperties": False}
            self.tools[fn.__name__] = Tool(fn.__name__, fn, inspect.cleandoc(fn.__doc__ or ""), schema, permission)
            return fn
        return wrap

    def _tool_definitions(self) -> list[dict]:
        # FIXED order (by name) → the prompt cache prefix doesn't change.
        return [{"name": t.name, "description": t.description, "input_schema": t.schema}
                for t in sorted(self.tools.values(), key=lambda t: t.name) if t.permission != "forbidden"]

    # ----------------------------------------------------------- 6. observability
    def trace(self, event: str, **data) -> None:
        record = {"time": round(time.time(), 2), "session": self.session, "event": event, **data}
        with self.trace_file.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")

    # ----------------------------------------------------------- 3+4. permissions and hooks
    def _execute_tool(self, name: str, tool_input: dict) -> tuple[str, bool]:
        tool = self.tools.get(name)
        if tool is None or tool.permission == "forbidden":
            return f"There's no tool named '{name}' or it's forbidden. Available tools: {', '.join(self.tools)}", True
        for hook in self.pre_hooks:
            block = hook(name, tool_input)
            if block:
                self.trace("hook_blocked", tool=name, reason=block)
                return f"Blocked: {block}", True
        if tool.permission == "approval":
            approved, reason = self.approval_function(name, tool_input) if self.approval_function else (False, "no approval mechanism")
            self.trace("approval", tool=name, approved=approved, reason=reason)
            if not approved:
                return f"User rejected: {reason}", True
        try:
            result = tool.function(**tool_input)
        except Exception as e:  # noqa: BLE001 — every error is reported to the model
            return f"Error ({type(e).__name__}): {e}", True
        for hook in self.post_hooks:
            extra = hook(name, tool_input, result)
            if extra:
                result += f"\n\n[harness note] {extra}"
        return result[:15_000], False   # 5. context: trim the output

    # ----------------------------------------------------------- 5. context
    @staticmethod
    def _mask(messages: list[dict], keep: int = 4) -> None:
        result_messages = [m for m in messages if m["role"] == "user" and isinstance(m["content"], list)]
        for m in result_messages[:-keep]:
            for b in m["content"]:
                if isinstance(b, dict) and b.get("type") == "tool_result" and not str(b.get("content", "")).startswith("[masked"):
                    b["content"] = f"[masked: old tool output of {len(str(b['content']))} characters]"

    # ----------------------------------------------------------- 1+7. loop and budget
    def run(self, task: str) -> str:
        messages: list[dict] = [{"role": "user", "content": task}]
        total_tokens, start = 0, time.time()
        self.trace("start", task=task, model=MODEL)

        for turn in range(1, self.budget.max_turns + 1):
            if time.time() - start > self.budget.max_seconds:
                return self._finish("time budget exceeded")
            response = self.client.messages.create(
                model=MODEL, max_tokens=16000, system=self.system, tools=self._tool_definitions(),
                messages=messages, output_config={"effort": "high"},
                cache_control={"type": "ephemeral"},
            )
            u = response.usage
            total_tokens += u.input_tokens + u.output_tokens
            self.trace("turn", turn=turn, stop=response.stop_reason, input=u.input_tokens, output=u.output_tokens,
                       cache_read=u.cache_read_input_tokens)
            print(f"[turn {turn}] stop={response.stop_reason} input={u.input_tokens} cache={u.cache_read_input_tokens}")
            messages.append({"role": "assistant", "content": response.content})

            if response.stop_reason in ("end_turn", "refusal", "max_tokens"):
                text = "".join(b.text for b in response.content if b.type == "text")
                return self._finish(response.stop_reason, text)
            if response.stop_reason == "pause_turn":
                continue

            results = []
            for b in response.content:
                if b.type == "tool_use":
                    t0 = time.time()
                    content, error = self._execute_tool(b.name, b.input)
                    self.trace("tool", tool=b.name, input=b.input, error=error, duration=round(time.time() - t0, 2))
                    print(f"   🔧 {b.name} {'❌' if error else '✓'}")
                    results.append({"type": "tool_result", "tool_use_id": b.id, "content": content, "is_error": error})
            messages.append({"role": "user", "content": results})

            if u.input_tokens > self.masking_threshold:   # threshold-based (not every turn → the cache is preserved)
                self._mask(messages)
                self.trace("masking", turn=turn)
            if total_tokens > self.budget.max_tokens:
                return self._finish("token budget exceeded")
        return self._finish("turn limit")

    def _finish(self, reason: str, text: str = "") -> str:
        self.trace("finish", reason=reason)
        print(f"\n■ Finished ({reason}). Trace file: {self.trace_file}")
        return text


# =============================================================== usage example
if __name__ == "__main__":
    AREA = (Path(__file__).parent / "workspace").resolve()

    def safe(path: str) -> Path:
        p = (AREA / path).resolve()
        if not p.is_relative_to(AREA):
            raise ValueError("Can't leave the workspace.")
        return p

    def terminal_approval(name: str, tool_input: dict) -> tuple[bool, str]:
        print(f"\n[APPROVAL] {name} {json.dumps(tool_input, ensure_ascii=False)[:200]}")
        answer = input("Do you approve? (y / n <reason>) ").strip()
        return (True, "") if answer.lower() == "y" else (False, answer[1:].strip() or "no reason given")

    h = Harness(
        system=("You are a careful Python developer. Your method: gather context → write the code → "
                "verify by writing and running tests. For long jobs, note your progress in PROGRESS.md. "
                "Don't consider the job done until the tests pass."),
        workspace=AREA,
        approval_function=terminal_approval,
    )

    @h.tool()
    def list_files() -> str:
        """Lists the files in the workspace."""
        return "\n".join(str(p.relative_to(AREA)) for p in AREA.rglob("*")
                         if p.is_file() and not p.name.startswith(".trace-")) or "(empty)"

    @h.tool()
    def read(path: str) -> str:
        """Reads a file. path: path relative to the workspace."""
        return safe(path).read_text(encoding="utf-8")

    @h.tool(permission="approval")
    def write(path: str, content: str) -> str:
        """Creates the file or overwrites it completely (requires user approval)."""
        p = safe(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        return f"Wrote {path}."

    @h.tool()
    def run_command(command: str) -> str:
        """Runs a 'python file.py' or 'python -m pytest' command in the workspace."""
        result = subprocess.run(command.split(), cwd=AREA, capture_output=True, text=True, timeout=60)
        return f"exit={result.returncode}\n{result.stdout[-3000:]}\n{result.stderr[-3000:]}"

    # PreToolUse-like hook: only allow python commands
    def python_only(name: str, tool_input: dict) -> str | None:
        if name == "run_command" and not tool_input.get("command", "").startswith(("python ", "python3 ")):
            return "Only 'python ...' commands can be run."
        return None

    # PostToolUse-like hook: add a reminder when a test file is written
    def remind_to_test(name: str, tool_input: dict, result: str) -> str | None:
        if name == "write" and tool_input.get("path", "").startswith("test_"):
            return "A test file was written; now verify by running it."
        return None

    h.pre_hooks.append(python_only)
    h.post_hooks.append(remind_to_test)

    task = " ".join(sys.argv[1:]) or "Write a calc.py module (add, multiply, divide — ValueError on division by zero) and verify it with test_calc.py."
    print(h.run(task))
