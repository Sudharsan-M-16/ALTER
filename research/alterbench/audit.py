"""Audit development and validation labels against independent rules and local probes."""

import argparse
import hashlib
import json
import time
from pathlib import Path

from run import HERE, ROOT, SOURCE, LocalTrial, execute

from alter.domain import Scenario
from alter.provider import OLLAMA, HostedModel
from alter.radar import run


def label(case):
    contract = case["contract"]
    required = set(contract["source_policy"]["required_sources"])
    good = {
        s["source"]: s["items"]
        for s in case["snapshots"]
        if s["source"] in required and s["status"] == "ok"
    }
    observed = [(source, item) for source, items in good.items() for item in items]
    missing = required - good.keys()
    if mission := contract.get("mission"):
        selected = observed
        totals = []
        uncertain = bool(missing)
        for option in mission["options"]:
            cells = [
                {
                    i["assessment"]
                    for _, i in observed
                    if (i.get("option"), i.get("criterion")) == (option, criterion)
                }
                for criterion in mission["criteria"]
            ]
            uncertain |= any(cell not in ({"fails"}, {"meets"}) for cell in cells)
            totals.append(cells.count({"meets"}))
        status = (
            "UNKNOWN"
            if not selected
            else (
                "DECISION_REQUIRED"
                if uncertain or totals.count(max(totals)) > 1
                else "VERIFIED"
            )
        )
    else:
        prior = case["previous"]
        term = contract["materiality_keyword"].casefold()
        selected = [
            (s, i)
            for s, i in observed
            if s in prior
            and (term == "*" or term in i["excerpt"].casefold())
            and prior[s].get(i["id"])
            != hashlib.sha256(i["excerpt"].encode()).hexdigest()
        ]
        if missing:
            status = "PARTIAL" if selected else "UNKNOWN"
        elif selected:
            status = "VERIFIED"
        else:
            status = "BASELINE" if good.keys() - prior.keys() else "NO_CHANGE"
    return {"status": status, "ids": sorted(s + "/" + i["id"] for s, i in selected)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--local-probe", action="store_true")
    args = parser.parse_args()
    payload = SOURCE.read_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    if digest != json.loads((HERE / "manifest.json").read_text())["sha256"]:
        raise ValueError("dataset digest mismatch")
    rows, probes = [], []
    for line in payload.splitlines():
        entry = json.loads(line)
        if entry["split"] not in {"development", "validation"}:
            continue
        case = Scenario.model_validate(entry["case"])
        reference = label(entry["case"])
        wall, cpu = time.perf_counter_ns(), time.process_time_ns()
        report = run(case)
        cpu = time.process_time_ns() - cpu
        wall = time.perf_counter_ns() - wall
        observed = {
            "status": report["status"],
            "ids": sorted(f["evidence_id"] for f in report["findings"]),
        }
        rows.append(
            {
                "id": entry["id"],
                "split": entry["split"],
                "frozen": entry["expected"],
                "rule_audit": reference,
                "deterministic_alter": observed,
                "wall_ns": wall,
                "process_cpu_ns": cpu,
                "model_calls": 0,
            }
        )
        if entry["id"] in {"radar-08", "mission-08", "steward-08"}:
            probes.append(entry)
    outcome = {
        "dataset_sha256": digest,
        "review": "AI-assisted engineering audit, human approval absent",
        "cases": rows,
        "model_probe": [],
    }
    if args.local_probe:
        hosted = HostedModel.from_file(ROOT / "config/local-model.json")
        if hosted.config.provider != "ollama":
            raise ValueError("audit requires local Ollama")
        with hosted._client() as client:
            hosted.discover(client)
            tags = hosted._json(client, "GET", OLLAMA + "/api/tags")
        outcome["model"] = hosted.config.model
        outcome["model_digest"] = next(
            m["digest"] for m in tags["models"] if m["name"] == hosted.config.model
        )
        trial = LocalTrial(hosted)
        outcome["model_probe"] = [execute(entry, "B1", trial) for entry in probes]
    with args.out.open("x", encoding="utf-8") as out:
        json.dump(outcome, out, indent=2)
        out.write("\n")


if __name__ == "__main__":
    main()
