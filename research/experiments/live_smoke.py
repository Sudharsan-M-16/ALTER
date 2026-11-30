"""Explicit, no-spend, disposable public-source smoke. Records actual outcomes including failures."""

import argparse
import hashlib
import json
import tempfile
import time
from pathlib import Path

from alter.domain import Scenario
from alter.provider import HostedModel
from alter.store import Store
from alter.templates import Request, compile_request
from alter.worker import Worker

ROOT = Path(__file__).resolve().parents[2]


def main(output):
    output.mkdir(parents=True, exist_ok=False)
    provider = HostedModel.from_file(ROOT / "config/local-model.json")
    assert provider.config.provider == "ollama"
    state = Path(tempfile.mkdtemp(prefix="alter-live-"))
    store = Store(state)
    store.migrate()
    worker = Worker(store, lease_seconds=180, provider=provider)
    model = provider.config.model
    try:
        for mode in ("research_radar", "decision_mission", "repository_steward"):
            req = Request(
                mode=mode,
                objective="Observe the approved public sample for the local integration smoke.",
                source_mode="public",
                provider="ollama",
                model=model,
                keyword="*",
                interval_seconds=65,
                grant_expires_at=store.now() + 600,
                repository="octocat/Hello-World",
                workload="Two inventory writers update independent rows.",
                options=["sqlite", "postgresql"],
                criteria=["independent_row_writes"],
            )
            data = compile_request(req)["case"]
            data["contract"]["baseline_behavior"] = "summarize_current"
            data["contract"]["limits"]["deadline_seconds"] = 240
            if mode == "research_radar":
                data["contract"]["source_policy"]["required_sources"] = [
                    "arxiv_recent_dc"
                ]
            if mode == "repository_steward":
                data["contract"]["repository"]["window"] = 1
            case = Scenario.model_validate(data)
            key = store.create(case)
            store.activate(key, 1, allow_public_feed=True, allow_model=model)
            runs = (
                store.tick()
                if mode != "decision_mission"
                else [store.enqueue(key, "one-shot")]
            )
            worker.drain()
            if mode == "research_radar":
                while len(runs) < 2:
                    time.sleep(1)
                    runs.extend(store.tick())
                worker.drain()
            for index, run in enumerate(runs, 1):
                record = store.inspect(run)
                record["approved_case"] = data
                record["rubric"] = "exact_excerpt_and_coverage_v1"
                record["source_tree_sha256"] = tree_hash()
                (output / f"{mode}-{index}.json").write_text(
                    json.dumps(record, indent=2) + "\n"
                )
                print(
                    mode, index, record["state"], record["model_attempts"], flush=True
                )
            store.pause(key)
    finally:
        store.engine.dispose()


def tree_hash():
    digest = hashlib.sha256()
    for path in sorted((ROOT / "src").rglob("*.py")):
        digest.update(str(path.relative_to(ROOT)).encode() + b"\0" + path.read_bytes())
    return digest.hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    main(parser.parse_args().out)
