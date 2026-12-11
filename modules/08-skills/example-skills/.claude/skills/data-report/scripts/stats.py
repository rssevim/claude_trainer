"""Produces summary statistics for the numeric columns of a CSV (standard library only).

Usage: python3 stats.py file.csv
"""
import csv
import json
import sys


def is_number(value: str) -> bool:
    try:
        float(value.replace(",", "."))
        return True
    except ValueError:
        return False


def main(path: str) -> None:
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise SystemExit("The CSV is empty.")
    result = {"record_count": len(rows), "columns": {}}
    for column in rows[0]:
        values = [r[column] for r in rows if r[column] not in ("", None)]
        if values and all(is_number(v) for v in values):
            numbers = [float(v.replace(",", ".")) for v in values]
            result["columns"][column] = {
                "count": len(numbers), "sum": round(sum(numbers), 2),
                "mean": round(sum(numbers) / len(numbers), 2),
                "min": min(numbers), "max": max(numbers),
            }
        else:
            result["columns"][column] = {"type": "text", "unique_values": len(set(values))}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 stats.py file.csv")
    main(sys.argv[1])
