"""Module 17 — The diamond graph: split → fan out → verify → merge → write-up.

    splitter (strong, 1 call) ──▶ workers (cheap model, parallel, isolated contexts)
                                        │ findings
                                        ▼
                               skeptic gate (strong model tries to DISPROVE each finding)
                                        │ survivors
                                        ▼
                               merge = CODE NODE (dedupe + rank, zero tokens)
                                        ▼
                               write-up (strong, 1 call)

What to notice:
- Workers never see each other's output (no echo chamber).
- Merging/deduping/ranking is plain Python — it has exactly one right answer.
- Model tiering: cheap model on the wide, repetitive nodes; strong model only on the
  split, the verdicts and the final write-up. Token usage is reported per node type.
- The gate is a soft gate (a model). In a real system put a hard gate (tests) in front of it.

Usage: python graph_diamond.py <directory with .py files> [max_files]
"""
import os
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Literal

import anthropic
from pydantic import BaseModel

STRONG = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")
CHEAP = os.environ.get("WORKER_MODEL", "claude-haiku-5-5")
client = anthropic.Anthropic()
usage: dict[str, int] = defaultdict(int)


class Slice(BaseModel):
    name: str
    files: list[str]
    lens: str                  # what this worker should look for


class Plan(BaseModel):
    slices: list[Slice]


class Finding(BaseModel):
    file: str
    line: int
    severity: Literal["high", "medium", "low"]
    claim: str


class Findings(BaseModel):
    items: list[Finding]


class Verdict(BaseModel):
    holds: bool
    reason: str


def call(role: str, model: str, schema: type[BaseModel], prompt: str, effort: str = "low"):
    r = client.messages.parse(model=model, max_tokens=6000, output_format=schema,
                              output_config={"effort": effort},
                              messages=[{"role": "user", "content": prompt}])
    usage[role] += r.usage.input_tokens + r.usage.output_tokens
    return r.parsed_output


# --- nodes -----------------------------------------------------------------------------
def splitter(files: dict[str, str]) -> Plan:
    listing = "\n".join(f"- {p} ({len(src.splitlines())} lines)" for p, src in files.items())
    return call("splitter", STRONG, Plan,
                "Split a bug audit of these files into 2-4 INDEPENDENT slices. Group by blast radius / "
                "concern, not alphabetically. Give each slice one lens (e.g. 'error handling and "
                f"resource cleanup'). Every file must appear in exactly one slice.\n{listing}", effort="medium")


def worker(s: Slice, files: dict[str, str]) -> list[Finding]:
    code = "\n\n".join(f"<file path='{p}'>\n{files[p]}\n</file>" for p in s.files if p in files)
    out = call("workers", CHEAP, Findings,
               f"Audit only these files, only through this lens: {s.lens}.\n"
               "Report real correctness bugs with file, line, severity and a one-sentence claim. "
               "No style comments. An empty list is a fine answer.\n" + code)
    return out.items


def skeptic(f: Finding, files: dict[str, str]) -> bool:
    src = files.get(f.file, "")
    lines = src.splitlines()
    window = "\n".join(f"{i+1}: {l}" for i, l in enumerate(lines) if abs(i + 1 - f.line) <= 25)
    v = call("gate", STRONG, Verdict,
             f"Try to DISPROVE this bug report. Only say holds=true if you cannot.\n"
             f"Claim ({f.severity}) at {f.file}:{f.line}: {f.claim}\n<code>\n{window}\n</code>")
    return v.holds


def merge(findings: list[Finding]) -> list[Finding]:
    """CODE NODE: dedupe + rank. No model needed — one correct answer, zero tokens."""
    seen, out = set(), []
    for f in findings:
        key = (f.file, f.line // 5, " ".join(f.claim.lower().split()[:6]))
        if key not in seen:
            seen.add(key)
            out.append(f)
    order = {"high": 0, "medium": 1, "low": 2}
    return sorted(out, key=lambda f: (order[f.severity], f.file, f.line))


def write_up(findings: list[Finding]) -> str:
    class Report(BaseModel):
        markdown: str
    body = "\n".join(f"- [{f.severity}] {f.file}:{f.line} — {f.claim}" for f in findings) or "(none)"
    return call("write-up", STRONG, Report,
                "Write a short audit report (summary line with counts, then the findings as a list, "
                f"then the top 3 to fix first) from these VERIFIED findings only:\n{body}").markdown


# --- graph -----------------------------------------------------------------------------
def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    max_files = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    files = {str(p.relative_to(root)): p.read_text(errors="ignore")
             for p in sorted(root.rglob("*.py"))[:max_files]}
    if not files:
        sys.exit(f"No .py files under {root}")

    plan = splitter(files)
    print(f"[split] {len(plan.slices)} slices: " + ", ".join(f"{s.name}({len(s.files)})" for s in plan.slices))

    with ThreadPoolExecutor(max_workers=8) as pool:          # fan out
        raw = [f for fs in pool.map(lambda s: worker(s, files), plan.slices) for f in fs]
    print(f"[fan-out] {len(raw)} raw findings")

    with ThreadPoolExecutor(max_workers=8) as pool:          # gate each finding independently
        verdicts = list(pool.map(lambda f: skeptic(f, files), raw))
    survivors = [f for f, ok in zip(raw, verdicts) if ok]
    print(f"[gate] {len(survivors)}/{len(raw)} findings survived the skeptic")

    merged = merge(survivors)                                 # code node
    print(f"[merge] {len(merged)} after dedupe\n")
    print(write_up(merged))

    print("\nTokens per node type:", dict(usage))


if __name__ == "__main__":
    main()
