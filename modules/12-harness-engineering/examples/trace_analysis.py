"""Module 12 — Summarizes the JSONL trace of mini_harness.py (no API calls).

Usage: python trace_analysis.py workspace/.trace-XXXX.jsonl
"""
import json
import sys
from collections import Counter, defaultdict


def analyze(path: str) -> None:
    events = [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]
    turns = [e for e in events if e["event"] == "turn"]
    tools = [e for e in events if e["event"] == "tool"]
    finish = next((e for e in events if e["event"] == "finish"), {})

    inp = sum(t["input"] for t in turns)
    out = sum(t["output"] for t in turns)
    cache = sum(t.get("cache_read") or 0 for t in turns)
    print(f"Turns             : {len(turns)}  (finish reason: {finish.get('reason', '?')})")
    print(f"Tokens            : input={inp:,}  output={out:,}")
    print(f"Cache hit rate    : {cache / (inp + cache) * 100 if inp + cache else 0:.1f}%")
    print(f"Approximate cost  : ${inp * 4 / 1e6 + cache * 0.2 / 1e6 + out * 20 / 1e6:.4f} (Opus 5.5 pricing)")

    counts = Counter(t["tool"] for t in tools)
    errors = Counter(t["tool"] for t in tools if t["error"])
    durations = defaultdict(float)
    for t in tools:
        durations[t["tool"]] += t.get("duration", 0)
    print("\nTool            calls  errors  total_time")
    for name, n in counts.most_common():
        print(f"{name:15} {n:5}  {errors[name]:6}  {durations[name]:8.2f}s")

    blocks = [e for e in events if e["event"] == "hook_blocked"]
    approvals = [e for e in events if e["event"] == "approval"]
    if blocks:
        print(f"\nHook blocks: {len(blocks)} → {[b['reason'] for b in blocks][:3]}")
    if approvals:
        print(f"Approval requests: {len(approvals)} (rejected: {sum(not a['approved'] for a in approvals)})")

    # Simple anomaly: the same tool+input 3 times in a row
    last = [json.dumps([t["tool"], t["input"]], sort_keys=True) for t in tools]
    for i in range(len(last) - 2):
        if last[i] == last[i + 1] == last[i + 2]:
            print(f"\n⚠️ Suspected repetition loop: {tools[i]['tool']} was called with the same input 3 times.")
            break


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python trace_analysis.py <trace.jsonl>")
    analyze(sys.argv[1])
