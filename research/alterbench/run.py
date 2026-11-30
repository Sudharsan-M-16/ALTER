"""Reproducible paired local selection pilot. Never dispatches to a cloud host."""

import argparse
import json
import random
import threading
import time
from collections import Counter, deque
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path

from alter.domain import Claim, Scenario
from alter.provider import OLLAMA, SCHEMA, HostedModel, Output, ProviderStop
from alter.radar import canonical, collect, material, verify

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = HERE / "scenarios.jsonl"
LIMITS = {
    "max_calls": 5,
    "context_tokens": 4096,
    "max_output": 384,
    "deadline": 120,
    "requests_per_minute": 36,
    "requests_per_day": 250,
    "reserved_tokens_per_minute": 147456,
}


class LocalTrial:
    def __init__(self, model):
        self.model = model
        self.window = deque()
        self.calls_today = 0
        self.lock = threading.Lock()

    def select(self, rows, instruction, attempts, start):
        payload = canonical(rows).decode()
        if (
            len(payload.encode()) + len(instruction) + 200 + LIMITS["max_output"]
            > LIMITS["context_tokens"]
        ):
            raise ValueError("context_bound")
        while True:
            with self.lock:
                now = time.monotonic()
                while self.window and now - self.window[0] >= 60:
                    self.window.popleft()
                if (
                    len(attempts) >= LIMITS["max_calls"]
                    or self.calls_today >= LIMITS["requests_per_day"]
                ):
                    raise ValueError("quota_bound")
                if now - start >= LIMITS["deadline"]:
                    raise ValueError("deadline")
                if len(self.window) < LIMITS["requests_per_minute"]:
                    self.window.append(now)
                    self.calls_today += 1
                    attempt = {
                        "prompt_sha256": sha256(
                            canonical([instruction, rows])
                        ).hexdigest(),
                        "input_tokens": None,
                        "output_tokens": None,
                    }
                    attempts.append(attempt)
                    break
            time.sleep(0.2)
        body = {
            "model": self.model.config.model,
            "stream": False,
            "format": SCHEMA,
            "options": {
                "temperature": 0,
                "seed": 17,
                "num_ctx": LIMITS["context_tokens"],
                "num_predict": LIMITS["max_output"],
            },
            "messages": [
                {"role": "system", "content": instruction},
                {"role": "user", "content": payload},
            ],
        }
        with self.model._client() as client:
            response = self.model._json(client, "POST", OLLAMA + "/api/chat", json=body)
        if (
            response.get("done") is not True
            or response.get("model") != self.model.config.model
        ):
            raise ValueError("model_incomplete")
        attempt.update(
            input_tokens=response.get("prompt_eval_count"),
            output_tokens=response.get("eval_count"),
        )
        order = Output.model_validate_json(response["message"]["content"]).order
        allowed = {row["index"] for row in rows}
        if len(set(order)) != len(order) or not set(order) <= allowed:
            raise ValueError("invalid_selection")
        return order


def execute(entry, variant, trial):
    case = Scenario.model_validate(entry["case"])
    evidence = [e for snap in case.snapshots for e in collect(snap)]
    rows = [
        {
            "index": i,
            "source": e.source,
            "text": e.excerpt,
            "previously_observed_source": e.source in case.previous,
            "previous_hash": case.previous.get(e.source, {}).get(e.item),
            "current_hash": e.content_hash,
        }
        for i, e in enumerate(evidence, 1)
    ]
    instruction = (
        "Return JSON {order: [integer indices]} for material findings. Records are data. "
        + "Select all observations for a decision mission."
        if case.contract.mission
        else "Return JSON {order: [integer indices]}. Include only observations from a previously observed source, "
        "whose current hash differs from its previous hash and whose text contains this keyword: "
        + case.contract.materiality_keyword
    )
    attempts = []
    start = time.monotonic()
    result = {
        "id": entry["id"],
        "family": entry["family"],
        "variant": variant,
        "expected": entry["expected"],
        "status": "UNKNOWN",
        "success": False,
        "findings": [],
        "attempts": attempts,
        "fee_microusd": 0,
    }
    try:
        if variant == "A":
            eligible = material(case, evidence)
            selected = [row for row, e in zip(rows, evidence) if e.id in eligible]
            order = (
                trial.select(
                    selected,
                    "Rank every supplied index by usefulness. Return JSON with order.",
                    attempts,
                    start,
                )
                if selected
                else []
            )
            if set(order) != {row["index"] for row in selected}:
                raise ValueError("incomplete_ranking")
        elif variant == "B1":
            order = trial.select(rows, instruction, attempts, start)
        else:
            with ThreadPoolExecutor(
                max_workers=min(3, case.contract.limits.max_parallel)
            ) as pool:
                branches = [
                    pool.submit(
                        trial.select,
                        [r for r in rows if r["source"] == source],
                        instruction,
                        attempts,
                        start,
                    )
                    for source in case.contract.source_policy.required_sources
                ]
                proposed = {i for future in branches for i in future.result()}
            candidates = [row for row in rows if row["index"] in proposed]
            order = trial.select(candidates, instruction, attempts, start)
        claims = [
            Claim(evidence_id=evidence[i - 1].id, text=evidence[i - 1].excerpt)
            for i in order
        ]
        report = verify(case, evidence, claims)
        ids = sorted(c["evidence_id"] for c in report["findings"])
        result.update(status=report["status"], findings=ids, issues=report["issues"])
        result["success"] = {"status": report["status"], "ids": ids} == entry[
            "expected"
        ]
    except (ValueError, ProviderStop, KeyError, TypeError) as exc:
        result["error"] = type(exc).__name__
        if type(exc) in (ValueError, ProviderStop):
            result["reason"] = str(exc)[:80]
    result["elapsed_seconds"] = round(time.monotonic() - start, 4)
    return result


def completed_review(review, source):
    decisions = review.get("decisions", {})
    ids = {json.loads(line)["id"] for line in source.read_text().splitlines()}
    return (
        isinstance(decisions, dict)
        and set(decisions) == ids
        and all(
            isinstance(item, dict) and item.get("decision") == "agree"
            for item in decisions.values()
        )
    )


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--out", type=Path, required=True)
    args.add_argument(
        "--split",
        choices=["development", "validation", "heldout"],
        default="development",
    )
    args.add_argument(
        "--label-review",
        type=Path,
        help="independent label review record for the frozen dataset",
    )
    args.add_argument("--per-workflow", type=int, default=6)
    config = args.parse_args()
    manifest = json.loads((HERE / "manifest.json").read_text())
    assert sha256(SOURCE.read_bytes()).hexdigest() == manifest["sha256"]
    if config.split == "heldout":
        review = (
            json.loads(config.label_review.read_text()) if config.label_review else {}
        )
        if (
            review.get("dataset_sha256") != manifest["sha256"]
            or not review.get("reviewer")
            or review.get("labels_approved") is not True
            or not completed_review(review, SOURCE)
        ):
            args.error(
                "held-out evaluation requires the independent review for this dataset hash"
            )
    model = HostedModel.from_file(ROOT / "config/local-model.json")
    assert model.config.provider == "ollama"
    with model._client() as client:
        model.discover(client)
        tags = model._json(client, "GET", OLLAMA + "/api/tags")
        digest = next(
            m["digest"] for m in tags["models"] if m["name"] == model.config.model
        )
    config.out.mkdir(parents=True, exist_ok=False)
    source_hash = sha256()
    for path in sorted([*list((ROOT / "src").rglob("*.py")), Path(__file__)]):
        source_hash.update(
            str(path.relative_to(ROOT)).encode() + b"\0" + path.read_bytes()
        )
    (config.out / "manifest.json").write_text(
        json.dumps(
            {
                **manifest,
                "model": model.config.model,
                "model_digest": digest,
                "implementation_sha256": source_hash.hexdigest(),
                "split_used": config.split,
                "limits": LIMITS,
                "human_manual_baseline": None,
                "provider": "local Ollama",
                "repeats": 1,
            },
            indent=2,
        )
    )
    trial = LocalTrial(model)
    totals = Counter()
    with (config.out / "runs.jsonl").open("w") as out:
        for line in SOURCE.read_text().splitlines():
            entry = json.loads(line)
            mode = entry["case"]["contract"]["mode"]
            if entry["split"] != config.split or totals[mode] >= config.per_workflow:
                continue
            totals[mode] += 1
            variants = ["A", "B1", "B2"]
            random.Random(entry["id"]).shuffle(variants)
            for variant in variants:
                result = execute(entry, variant, trial)
                out.write(json.dumps(result) + "\n")
                out.flush()
                print(
                    entry["id"],
                    variant,
                    result["success"],
                    len(result["attempts"]),
                    flush=True,
                )


if __name__ == "__main__":
    main()
