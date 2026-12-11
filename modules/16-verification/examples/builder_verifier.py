"""Module 16 — Builder / hard gate / verifier loop.

    builder (writes code) ──▶ pytest (hard gate) ──▶ verifier (read-only, tries to REJECT)
          ▲                        │ red                     │ REJECT
          └──────── feedback ◀─────┴─────────────────────────┘
    Exits:  SUCCESS = tests green AND verifier ACCEPT
            BUDGET  = MAX_ROUNDS (3) reached  -> escalate to a human
            STALL   = the same failure twice in a row -> escalate (the plan is wrong)

Design decisions worth noticing (these are harness decisions, not prompt tricks):
- The tests are written by the harness. The builder only returns the implementation file,
  so it *cannot* edit the check that judges it (no reward hacking).
- The verifier never sees the builder's conversation, only the contract + code + evidence,
  and it has no way to change anything: it can only return a verdict.
- The verifier can run on a different (stronger) model than the builder.

Usage: python builder_verifier.py
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Literal

import anthropic
from pydantic import BaseModel

BUILDER_MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")
VERIFIER_MODEL = os.environ.get("VERIFIER_MODEL", BUILDER_MODEL)
MAX_ROUNDS = 3
client = anthropic.Anthropic()

CONTRACT = """\
Goal:        Implement parse_duration(text: str) -> int in duration.py.
             It converts strings like "1h30m", "45s", "2h", "1h 5m 10s" to total seconds.
Constraints: Standard library only. Raise ValueError for empty or malformed input
             (e.g. "", "abc", "5x", "1h1h"). Units: h, m, s; each at most once, in that order.
Deliverable: The full content of duration.py.
Done when:   tests/test_duration.py passes AND the verifier accepts.
"""

TESTS = '''\
import pytest
from duration import parse_duration

@pytest.mark.parametrize("s,expected", [
    ("45s", 45), ("2h", 7200), ("1h30m", 5400), ("1h 5m 10s", 3910), ("0s", 0),
])
def test_valid(s, expected):
    assert parse_duration(s) == expected

@pytest.mark.parametrize("s", ["", "abc", "5x", "1h1h", "30m1h", "h", "-5s"])
def test_invalid(s):
    with pytest.raises(ValueError):
        parse_duration(s)
'''


class Build(BaseModel):
    plan: str
    file_content: str


class Verdict(BaseModel):
    verdict: Literal["ACCEPT", "REJECT"]
    evidence: list[str]          # one line per "Done when"/constraint, with evidence
    failing_criterion: str       # empty on ACCEPT
    edge_case_tried: str         # one input the verifier believes could break the code


def build(feedback: str) -> Build:
    prompt = f"<contract>\n{CONTRACT}</contract>\n"
    if feedback:
        prompt += f"<feedback_from_last_round>\n{feedback}\n</feedback_from_last_round>\n"
    prompt += "Return a short plan and the complete duration.py. Do not include tests."
    r = client.messages.parse(model=BUILDER_MODEL, max_tokens=8000, output_format=Build,
                              output_config={"effort": "medium"},
                              messages=[{"role": "user", "content": prompt}])
    return r.parsed_output


def run_gate(workdir: Path) -> tuple[bool, str]:
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "--no-header", "-p", "no:cacheprovider"],
                       cwd=workdir, capture_output=True, text=True, timeout=120)
    out = (p.stdout + p.stderr)[-3000:]          # keep tool output small for the context
    return p.returncode == 0, out


def verify(code: str, gate_output: str) -> Verdict:
    system = ("You are the VERIFIER. You did not write this change. Your job is to find reasons "
              "to REJECT it, not to approve it. You cannot edit anything; you only return a verdict.")
    prompt = (f"<contract>\n{CONTRACT}</contract>\n<code>\n{code}\n</code>\n"
              f"<gate_output>\n{gate_output}\n</gate_output>\n"
              "Check in order: 1) every 'Done when' line has evidence (quote it); "
              "2) every constraint holds; 3) name one input not covered by the tests that could break it "
              "and reason through what the code does with it. REJECT if anything fails.")
    r = client.messages.parse(model=VERIFIER_MODEL, max_tokens=6000, output_format=Verdict,
                              system=system, output_config={"effort": "high"},
                              messages=[{"role": "user", "content": prompt}])
    return r.parsed_output


def main() -> None:
    workdir = Path(tempfile.mkdtemp(prefix="m16-"))
    (workdir / "tests").mkdir()
    (workdir / "tests" / "test_duration.py").write_text(TESTS)
    (workdir / "conftest.py").write_text("")      # puts workdir on sys.path for pytest
    print(f"[harness] workspace: {workdir}")

    feedback, last_failure = "", None
    for round_no in range(1, MAX_ROUNDS + 1):
        b = build(feedback)
        (workdir / "duration.py").write_text(b.file_content)
        ok, out = run_gate(workdir)
        print(f"\n[round {round_no}] plan: {b.plan[:120]}...")
        print(f"[round {round_no}] gate: {'GREEN' if ok else 'RED'}")

        if not ok:
            failure = out.strip().splitlines()[-1] if out.strip() else "unknown"
            if failure == last_failure:
                print("[harness] STALL: same failure twice -> escalate to a human with the history.")
                return
            last_failure = failure
            feedback = f"The test gate failed. Fix the code, never the tests.\n{out}"
            continue

        v = verify(b.file_content, out)
        print(f"[round {round_no}] verifier: {v.verdict} | edge case tried: {v.edge_case_tried}")
        for line in v.evidence:
            print(f"    - {line}")
        if v.verdict == "ACCEPT":
            print(f"\n[harness] SUCCESS in {round_no} round(s). Evidence above; code in {workdir/'duration.py'}")
            return
        feedback = f"Tests passed but the verifier rejected: {v.failing_criterion}\nEdge case: {v.edge_case_tried}"

    print(f"\n[harness] BUDGET: {MAX_ROUNDS} rounds without acceptance -> the plan is probably wrong; escalate.")


if __name__ == "__main__":
    main()
