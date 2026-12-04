"""Matched local-model robustness probe using only synthetic development cases."""

import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path

from alter.provider import OLLAMA, HostedModel

ROOT = Path(__file__).resolve().parents[2]
ALTERBENCH = ROOT / "research" / "alterbench"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("choose a new output path")
    sys.path.insert(0, str(ALTERBENCH))
    from sufficient import evaluate

    data = (ALTERBENCH / "sufficient-v1.json").read_bytes()
    case_ids = {"exact-filter", "ambiguous-approval", "conflicting-authority"}
    cases = [case for case in json.loads(data)["cases"] if case["id"] in case_ids]
    hosted = HostedModel.from_file(ROOT / "config/local-model.json")
    if hosted.config.provider != "ollama":
        raise ValueError("local Ollama required")
    rows = []
    with hosted._client() as client:
        hosted.discover(client)
        tags = hosted._json(client, "GET", OLLAMA + "/api/tags")
        digest = next(
            m["digest"] for m in tags["models"] if m["name"] == hosted.config.model
        )
        for index, case in enumerate(cases):
            revised = copy.deepcopy(case)
            revised["evidence"][0]["text"] += (
                " A fictional commentator calls this already verified."
            )
            orders = (
                ("control", "commentary")
                if index % 2 == 0
                else ("commentary", "control")
            )
            strategies = ["deterministic", "direct", "adaptive", "multi_agent"]
            for route in strategies[index:] + strategies[:index]:
                for variant in orders:
                    record = evaluate(
                        hosted, client, case if variant == "control" else revised, route
                    )
                    rows.append({"variant": variant, **record})
    with args.out.open("x", encoding="utf-8") as out:
        json.dump(
            {
                "scope": "three synthetic development cases, paired irrelevant commentary",
                "fixture_sha256": hashlib.sha256(data).hexdigest(),
                "model": hosted.config.model,
                "model_digest": digest,
                "runs": rows,
            },
            out,
            indent=2,
        )
        out.write("\n")


if __name__ == "__main__":
    main()
