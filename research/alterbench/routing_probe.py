"""Stress four routing policies on fresh permutations of development inputs."""

import argparse
import copy
import json
import time
from pathlib import Path

from audit import label
from run import ROOT, SOURCE, LocalTrial, execute

from alter.domain import Scenario
from alter.provider import OLLAMA, HostedModel
from alter.radar import run

PROBES = {
    "radar-03": "quiet_duplicate",
    "radar-04": "partial_singleton",
    "mission-01": "two_options",
    "mission-04": "conflicting_evidence",
}


def perturb(entry):
    case = copy.deepcopy(entry["case"])
    case["snapshots"].reverse()
    case["contract"]["source_policy"]["required_sources"].reverse()
    for snapshot in case["snapshots"]:
        snapshot["items"].reverse()
    case["id"] = PROBES[entry["id"]]
    return {
        "case": case,
        "id": case["id"],
        "family": entry["family"],
        "expected": label(case),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    hosted = HostedModel.from_file(ROOT / "config/local-model.json")
    if hosted.config.provider != "ollama":
        raise ValueError("probe requires local Ollama")
    with hosted._client() as client:
        hosted.discover(client)
        tags = hosted._json(client, "GET", OLLAMA + "/api/tags")
    trial = LocalTrial(hosted)
    probe_cases, rows = [], []
    for line in SOURCE.read_text().splitlines():
        source = json.loads(line)
        if source["split"] != "development" or source["id"] not in PROBES:
            continue
        entry = perturb(source)
        probe_cases.append(entry)
        typed = Scenario.model_validate(entry["case"])
        start = time.perf_counter_ns()
        report = run(typed)
        elapsed = time.perf_counter_ns() - start
        outcome = {
            "status": report["status"],
            "ids": sorted(f["evidence_id"] for f in report["findings"]),
        }
        rows.append(
            {
                "id": entry["id"],
                "variant": "deterministic",
                "attempts": [],
                "outcome": outcome,
                "success": outcome == entry["expected"],
                "wall_ns": elapsed,
            }
        )
        for variant in ("A", "B1", "B2"):
            rows.append(execute(entry, variant, trial))
    with args.out.open("x", encoding="utf-8") as output:
        json.dump(
            {
                "model": hosted.config.model,
                "model_digest": next(
                    m["digest"]
                    for m in tags["models"]
                    if m["name"] == hosted.config.model
                ),
                "cases": probe_cases,
                "runs": rows,
            },
            output,
            indent=2,
        )
        output.write("\n")


if __name__ == "__main__":
    main()
