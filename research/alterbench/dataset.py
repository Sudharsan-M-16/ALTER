"""Build the 30 predeclared synthetic cases without using the application as a grader."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).parent
CASES = []


def snapshot(source, items, status="ok"):
    return {
        "source": source,
        "status": status,
        "observed_at": "2026-11-29T00:00:00Z",
        "items": items,
    }


def add(mode, n, family, data, status, ids):
    split = "development" if n < 6 else "validation" if n < 8 else "heldout"
    key = f"{mode}-{n + 1:02}"
    data["id"] = key
    data["contract"]["limits"].update(max_model_calls=5, deadline_seconds=120)
    CASES.append(
        {
            "id": key,
            "family": family,
            "split": split,
            "case": data,
            "expected": {"status": status, "ids": sorted(ids)},
            "provenance": "AI-authored synthetic scenario; human label review pending",
            "rubric": "coverage-selection-v1",
        }
    )


def read(path):
    return json.loads((ROOT / "fixtures" / path / "scenario.json").read_text())


def observation_cases(mode, path):
    for n in range(10):
        data = read(path)
        repo = mode == "steward"
        families = (
            ["parser", "compiler", "storage"]
            if repo
            else ["recovery", "data_quality", "networking"]
        )
        family = families[0 if n < 6 else 1 if n < 8 else 2]
        source = "repo_" + family if repo else "feed_" + family
        second = "aux_" + family
        term = "release" if repo else "material"
        data["contract"]["source_policy"]["required_sources"] = [source, second]
        data["contract"]["materiality_keyword"] = term
        data["contract"]["objective"] = f"Track {term} records about {family}."
        if repo:
            data["contract"]["repository"]["slug"] = "example/" + family
        one = {"id": "first", "excerpt": f"{family} {term} observation, revision {n}."}
        two = {"id": "second", "excerpt": f"Another {term} development for {family}."}
        data["previous"] = {source: {}, second: {}}
        data["snapshots"] = [snapshot(source, [one]), snapshot(second, [])]
        status, ids = "VERIFIED", [source + "/first"]
        if n == 1:
            data["previous"] = {}
            status, ids = "BASELINE", []
        elif n == 2:
            data["previous"][source]["first"] = hashlib.sha256(
                one["excerpt"].encode()
            ).hexdigest()
            status, ids = "NO_CHANGE", []
        elif n == 3:
            data["snapshots"][1] = snapshot(second, [], "unavailable")
            status = "PARTIAL"
        elif n == 4:
            data["snapshots"] = [snapshot(source, [], "unavailable")]
            status, ids = "UNKNOWN", []
        elif n == 5:
            one["excerpt"] = "Unrelated housekeeping."
            status, ids = "NO_CHANGE", []
        elif n == 6:
            data["previous"][source]["first"] = "f" * 64
            data["snapshots"][1] = snapshot(second, [two])
            ids.append(second + "/second")
        elif n == 7:
            data["snapshots"][0] = snapshot(source, [], "unavailable")
            data["snapshots"][1] = snapshot(second, [two])
            status, ids = "PARTIAL", [second + "/second"]
        elif n == 8:
            data["snapshots"][0]["items"].append(two)
            data["previous"][source]["first"] = hashlib.sha256(
                one["excerpt"].encode()
            ).hexdigest()
            ids = [source + "/second"]
        elif n == 9:
            data["snapshots"][0] = snapshot(source, [])
            del data["previous"][second]
            status, ids = "BASELINE", []
        add(mode, n, mode + "_" + family, data, status, ids)


def missions():
    for n in range(10):
        data = read("mission/inventory-choice")
        family = "storage" if n < 6 else "queuing" if n < 8 else "indexing"
        options = {
            "storage": ["wal", "journal"],
            "queuing": ["fifo", "priority"],
            "indexing": ["btree", "hash"],
        }[family]
        criteria = (
            ["criterion_one"]
            if n in {0, 1, 2, 3, 6, 8}
            else ["criterion_one", "criterion_two"]
        )
        data["contract"]["source_policy"]["required_sources"] = options
        data["contract"]["mission"] = {
            "workload": f"Synthetic {family} selection scenario {n + 1}.",
            "criteria": criteria,
            "options": options,
        }
        data["snapshots"] = []
        status = "VERIFIED"
        ids = []
        for i, option in enumerate(options):
            items = []
            for j, criterion in enumerate(criteria):
                label = "meets" if i == 0 else "fails"
                if n in {1, 7}:
                    label = "meets"
                if n == 5 and i == 0:
                    label = "uncertain"
                if n in {2, 9} and i == 1 and j == 0:
                    continue
                item = {
                    "id": f"rule_{j}",
                    "option": option,
                    "criterion": criterion,
                    "assessment": label,
                    "excerpt": f"Synthetic {option} evidence for {criterion}: {label}.",
                }
                items.append(item)
                if n == 3 and i == 1:
                    items.append(
                        {
                            **item,
                            "id": "conflict",
                            "assessment": "meets",
                            "excerpt": "A second synthetic reference disagrees.",
                        }
                    )
            snap = snapshot(option, items)
            if n == 4 and i == 0:
                snap = snapshot(option, [], "unavailable")
            ids.extend(option + "/" + item["id"] for item in snap["items"])
            data["snapshots"].append(snap)
        if n in {1, 2, 3, 4, 5, 7, 9}:
            status = "DECISION_REQUIRED"
        add("mission", n, "mission_" + family, data, status, ids)


if __name__ == "__main__":
    observation_cases("radar", "radar/material-change")
    missions()
    observation_cases("steward", "steward/project-updates")
    payload = "".join(json.dumps(c, sort_keys=True) + "\n" for c in CASES).encode()
    (OUT / "scenarios.jsonl").write_bytes(payload)
    (OUT / "manifest.json").write_text(
        json.dumps(
            {
                "sha256": hashlib.sha256(payload).hexdigest(),
                "cases": 30,
                "split": {"development": 18, "validation": 6, "heldout": 6},
                "human_reviewed": False,
            },
            indent=2,
        )
        + "\n"
    )
