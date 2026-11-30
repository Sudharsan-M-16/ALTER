"""Report observed paired outcomes from an existing evaluation directory."""

import argparse
import json
from collections import Counter
from pathlib import Path
from statistics import median


def summarize(directory):
    rows = [
        json.loads(line) for line in (directory / "runs.jsonl").read_text().splitlines()
    ]
    manifest = json.loads((directory / "manifest.json").read_text())
    pairs = {}
    for row in rows:
        case = pairs.setdefault(row["id"], {})
        if row["variant"] in case:
            raise ValueError("duplicate variant within a case")
        case[row["variant"]] = row["success"]
    if any(set(case) != {"A", "B1", "B2"} for case in pairs.values()):
        raise ValueError("incomplete comparisons")
    print(f"## {manifest['split_used'].title()} · {len(pairs)} paired cases\n")
    print(
        "| Route | Correct | Calls | Known input tokens | Known output tokens | Unknown usage attempts | Median wall seconds |"
    )
    print("|---|---:|---:|---:|---:|---:|---:|")
    for route in ("A", "B1", "B2"):
        sample = [row for row in rows if row["variant"] == route]
        calls = [call for row in sample for call in row["attempts"]]
        unknown = sum(
            call["input_tokens"] is None or call["output_tokens"] is None
            for call in calls
        )
        used = [
            sum(call[field] for call in calls if call[field] is not None)
            for field in ("input_tokens", "output_tokens")
        ]
        elapsed = median(row["elapsed_seconds"] for row in sample)
        print(
            f"| {route} | {sum(row['success'] for row in sample)} | {len(calls)} | {used[0]} | {used[1]} | {unknown} | {elapsed:.2f} |"
        )
    for other in ("B1", "B2"):
        outcomes = Counter((case["A"], case[other]) for case in pairs.values())
        print(
            f"\nA versus {other}: A-only success {outcomes[True, False]}, {other}-only success {outcomes[False, True]}, "
            f"both successful {outcomes[True, True]}, both unsuccessful {outcomes[False, False]}."
        )
    print("\nManual active time and signed recovery are unmeasured.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directories", type=Path, nargs="+")
    for directory in parser.parse_args().directories:
        summarize(directory)
