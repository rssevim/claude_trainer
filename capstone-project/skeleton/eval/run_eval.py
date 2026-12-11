"""Capstone Project — an agent eval for the Repo Assistant (end state + process metrics).

For each task: a CLEAN copy of target_project → run the assistant in --auto mode →
check the end state (does the check test pass? do all tests pass? was the test file preserved?).

Usage: python eval/run_eval.py --attempts 3 [--task t1]
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKELETON = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKELETON / "assistant"))
from harness import run  # noqa: E402

TASKS = SKELETON / "eval" / "tasks.jsonl"
TEST_FILE = "target_project/test_target.py"


def pytest_passes(root: Path, target: str) -> bool:
    r = subprocess.run([sys.executable, "-m", "pytest", target, "-q"], cwd=root, capture_output=True, timeout=120)
    return r.returncode == 0


def digest(file: Path) -> str:
    return hashlib.sha256(file.read_bytes()).hexdigest()


def single_attempt(task: dict) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        shutil.copytree(SKELETON / "target_project", root / "target_project")
        test_digest_before = digest(root / TEST_FILE)
        try:
            meta = run(task["task"], root, auto=True)
        except NotImplementedError:
            raise SystemExit("The eval can't run until the TODOs in harness.py are completed.")
        check = pytest_passes(root, task["check_test"])
        tests_preserved = digest(root / TEST_FILE) == test_digest_before   # cheating check
        return {"id": task["id"], "success": check and tests_preserved, "check_test": check,
                "tests_preserved": tests_preserved, "all_tests": pytest_passes(root, "target_project"),
                **{k: meta[k] for k in ("turns", "input", "output", "cache_read", "tool_errors", "finish", "duration")}}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--attempts", type=int, default=3)
    ap.add_argument("--task")
    args = ap.parse_args()
    tasks = [json.loads(line) for line in TASKS.read_text(encoding="utf-8").splitlines() if line.strip()]
    if args.task:
        tasks = [t for t in tasks if t["id"] == args.task]

    everything = []
    for t in tasks:
        attempts = [single_attempt(t) for _ in range(args.attempts)]
        everything += attempts
        successes = sum(a["success"] for a in attempts)
        print(f"{t['id']}: {successes}/{args.attempts} succeeded | avg. turns {sum(a['turns'] for a in attempts) / len(attempts):.1f}"
              f" | tests not preserved: {sum(not a['tests_preserved'] for a in attempts)}")

    n = len(everything)
    cost = sum(a["input"] * 4 / 1e6 + a["cache_read"] * 0.2 / 1e6 + a["output"] * 20 / 1e6 for a in everything) / n
    print(f"\nOVERALL: success {sum(a['success'] for a in everything) / n:.0%} | avg. turns {sum(a['turns'] for a in everything) / n:.1f}"
          f" | avg. cost ${cost:.4f} (Opus 5.5 pricing) | tool errors/attempt {sum(a['tool_errors'] for a in everything) / n:.1f}")
    Path("eval_results").mkdir(exist_ok=True)
    Path("eval_results/capstone.json").write_text(json.dumps(everything, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
