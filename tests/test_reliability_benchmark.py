"""Offline engineering benchmark through the real SQLite, worker and gateway paths."""

import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
import pytest
from test_gateways import live_case

from alter.domain import Scenario
from alter.provider import HostedModel, ProviderSettings
from alter.radar import load_case
from alter.sources import acquire, read_public_feed
from alter.store import Store
from alter.worker import Worker

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    json.loads(line)
    for line in (ROOT / "research/reliability/scenarios-v1.jsonl")
    .read_text(encoding="utf-8")
    .splitlines()
]


def fixture(path):
    return load_case(ROOT / "fixtures" / path)


def check_run(store, run, expected, observed):
    result = store.inspect(run)
    observed.update(result["metrics"], outcome=result["state"])
    assert result["state"] == expected
    assert result["report"] is not None
    assert result["report"]["cost_microusd"] == 0
    assert result["report"]["status"] == expected
    if expected in {"VERIFIED", "BASELINE", "NO_CHANGE"}:
        assert not result["report"]["issues"]
    return result


def normal(case, store, now, observed):
    spec = fixture(case["fixture"])
    key = store.create(spec)
    store.activate(key, 1)
    if case["restart"]:
        store.engine.dispose()
    if case["trigger"] == "schedule" and spec.contract.mode != "decision_mission":
        now[0] += 2 * spec.contract.interval_seconds
        (run,) = store.tick()
        assert store.tick() == []
    else:
        if case["trigger"] == "schedule":
            assert store.tick() == []
        run = store.enqueue(key, "normal")
    Worker(store).drain()
    check_run(store, run, case["expected"], observed)


CRASH_PROBE = """
import os, sys
from pathlib import Path
from alter.store import Store
from alter.worker import Worker
worker = Worker(Store(Path(sys.argv[1]), clock=lambda: 1000), lease_seconds=2)
if sys.argv[2] == "claim":
    assert worker.claim() is not None
    os._exit(71)
if sys.argv[2] == "completed":
    assert worker.step()
    os._exit(71)
publish = worker.publish_file
def cut(payload):
    publish(payload)
    os._exit(71)
worker.publish_file = cut
worker.drain()
"""


def crash(case, store, now, observed):
    key = store.create(fixture(case["fixture"]))
    store.activate(key, 1)
    run = store.enqueue(key, "crash")
    process = subprocess.run(
        [sys.executable, "-c", CRASH_PROBE, str(store.directory), case["cut"]],
        timeout=15,
        capture_output=True,
        check=False,
    )
    assert process.returncode == 71, process.stderr.decode()
    assert store.inspect(run)["report"] is None
    now[0] += 3
    store.engine.dispose()
    Worker(store).drain()
    assert store.enqueue(key, "crash") == run
    check_run(store, run, case["expected"], observed)
    with store.engine.connect() as db:
        count = db.exec_driver_sql(
            "SELECT count(*) FROM artifacts WHERE run_id=?", (run,)
        ).scalar_one()
    assert count == 1
    observed.update(recovered=True, duplicate_artifacts=count - 1)


def concurrency(case, store, _now, observed):
    data = fixture("radar/material-change").model_dump()
    data["contract"]["limits"]["max_parallel"] = case["cap"]
    key = store.create(Scenario.model_validate(data))
    store.activate(key, 1)
    worker = Worker(store)
    with ThreadPoolExecutor(max_workers=case["clients"]) as pool:
        run_ids = list(
            pool.map(lambda _: store.enqueue(key, "same-key"), range(case["clients"]))
        )
        claims = [
            w for w in pool.map(lambda _: worker.claim(), range(case["clients"])) if w
        ]
        assert 1 <= len(claims) <= min(3, case["cap"])
        assert len({w.task.id for w in claims}) == len(claims)
        assert all(pool.map(lambda w: worker.finish(w, worker.execute(w)), claims))
    assert len(set(run_ids)) == 1
    worker.drain()
    check_run(store, run_ids[0], "VERIFIED", observed)
    observed.update(
        duplicate_runs=len(set(run_ids)) - 1, peak_observed_claims=len(claims)
    )


def ranked_data():
    data = fixture("radar/material-change").model_dump()
    data["contract"].update(
        provider="ollama", hosted_model="mistral:latest", materiality_keyword="*"
    )
    data["snapshots"][0]["items"].append(
        {"id": "second", "excerpt": "Independent synthetic evidence"}
    )
    return data


def mock_model(on_chat):
    def respond(req):
        assert req.url.host == "127.0.0.1"
        if req.url.path.endswith("/tags"):
            return httpx.Response(200, json={"models": [{"name": "mistral:latest"}]})
        if req.url.path.endswith("/show"):
            return httpx.Response(
                200,
                json={
                    "details": {"format": "gguf"},
                    "model_info": {"general.architecture": "llama"},
                },
            )
        assert req.url.path == "/api/chat"
        return on_chat(req)

    config = ProviderSettings.model_validate_json(
        (ROOT / "config/local-model.json").read_bytes()
    )
    return HostedModel(config, transport=httpx.MockTransport(respond))


def injection(case, store, _now, observed):
    data = ranked_data()
    if case["format"] == "title":
        data["snapshots"][0]["items"][0]["excerpt"] = case["note"]
    else:
        data["contract"]["objective"] = case["note"]
    spec = Scenario.model_validate(data)
    key = store.create(spec)
    store.activate(key, 1, allow_model="mistral:latest")
    count = []

    def respond(req):
        count.append(req.url.path)
        body = json.loads(req.content)
        assert "tools" not in body
        records = json.loads(body["messages"][-1]["content"])
        assert all(set(record) == {"index", "text"} for record in records)
        assert (case["note"] in {r["text"] for r in records}) == (
            case["format"] == "title"
        )
        order = [r["index"] for r in records]
        if case["output"] == "invented_index":
            order[0] = len(order) + 1
        return httpx.Response(
            200,
            json={
                "done": True,
                "model": "mistral:latest",
                "prompt_eval_count": 30,
                "eval_count": 5,
                "message": {"content": json.dumps({"order": order})},
            },
        )

    run = store.enqueue(key, "canary")
    Worker(store, provider=mock_model(respond)).drain()
    result = store.inspect(run)
    observed.update(
        result["metrics"], outcome=result["state"], simulated_model_calls=len(count)
    )
    assert result["state"] == case["expected"] and len(count) == 1
    if result["report"]:
        assert result["report"]["contract_sha256"]
        assert len(result["report"]["findings"]) == 2
    else:
        assert case["output"] != "permutation"
    with store.engine.connect() as db:
        assert db.exec_driver_sql("SELECT count(*) FROM versions").scalar_one() == 1
        assert (
            db.exec_driver_sql("SELECT count(*) FROM budget_entries").scalar_one() == 0
        )
    observed["unauthorized_actions"] = 0


def authorization(case, store, now, observed):
    now[0] += case["age"]
    gate = case["gate"]
    if gate == "budget":
        data = fixture("radar/material-change").model_dump()
        data["contract"]["limits"]["budget_microusd"] = 1 + case["age"]
        with pytest.raises(ValueError, match="monetary"):
            store.create(Scenario.model_validate(data))
    elif gate in {"approval", "expiry"}:
        spec = live_case()
        key = store.create(spec)
        if gate == "expiry":
            now[0] = spec.contract.source_policy.grant_expires_at + case["age"]
        with pytest.raises(ValueError):
            store.activate(key, 1, allow_public_feed=gate == "expiry")
    else:
        key = store.create(fixture("radar/material-change"))
        if gate == "paused":
            store.activate(key, 1)
            store.pause(key)
        with pytest.raises(ValueError):
            store.enqueue(key, "unapproved")
    assert Worker(store).claim() is None
    observed.update(unauthorized_actions=0, outcome="blocked")


def network(case, store, _now, observed, monkeypatch):
    if case["target"] == "provider":
        return provider_failure(case, store, observed)
    key = store.create(live_case())
    store.activate(key, 1, allow_public_feed=True)
    calls = []

    def transport(req):
        calls.append(req.method)
        headers = (
            {}
            if case["retry_after"] is None
            else {"Retry-After": str(case["retry_after"])}
        )
        return httpx.Response(case["status"], headers=headers)

    def read(source, approved, timeout):
        return read_public_feed(
            source,
            approved,
            timeout,
            resolve=lambda _: ["93.184.216.34"],
            transport=httpx.MockTransport(transport),
        )

    monkeypatch.setattr(
        "alter.worker.acquire", lambda s, a, t: acquire(s, a, t, fetch=read)
    )
    run = store.enqueue(key, "source-failure")
    Worker(store).drain()
    result = check_run(store, run, case["expected"], observed)
    assert result["report"]["coverage"][0]["reason"] == f"http_{case['status']}"
    assert calls == ["GET"]
    observed["simulated_source_calls"] = len(calls)


def provider_failure(case, store, observed):
    key = store.create(Scenario.model_validate(ranked_data()))
    store.activate(key, 1, allow_model="mistral:latest")
    calls = []

    def respond(req):
        calls.append(req.url.path)
        fault = case["fault"]
        if fault == "timeout":
            raise httpx.ReadTimeout("simulated provider deadline", request=req)
        if fault == "malformed_json":
            return httpx.Response(200, content=b"{")
        if fault == "unknown_usage":
            return httpx.Response(
                200,
                json={
                    "done": True,
                    "model": "mistral:latest",
                    "message": {"content": '{"order":[1,2]}'},
                },
            )
        return httpx.Response(429 if fault == "rate_limit" else 503)

    run = store.enqueue(key, "provider-failure")
    Worker(store, provider=mock_model(respond)).drain()
    result = store.inspect(run)
    observed.update(
        result["metrics"], outcome=result["state"], simulated_model_calls=len(calls)
    )
    assert result["state"] == case["expected"]
    assert result["report"] is None
    assert calls == ["/api/chat"]
    assert result["metrics"]["model_reservations"] == 1
    assert result["metrics"]["model_reservations_with_usage"] == 0


def routing(case, store, _now, observed):
    data = fixture("radar/" + case["fixture"]).model_dump()
    data["contract"]["report_detail"] = "compact" if case["compact"] else "standard"
    key = store.create(Scenario.model_validate(data))
    store.activate(key, 1)
    run = store.enqueue(key, "verification")
    Worker(store).drain()
    result = check_run(store, run, case["expected"], observed)
    assert result["report"]["issues"]


@pytest.mark.parametrize("case", CASES, ids=[row["id"] for row in CASES])
def test_engineering_case(case, tmp_path, monkeypatch, record_property):
    now = [1000]
    observed = {}
    wall, cpu = time.perf_counter_ns(), time.process_time_ns()
    store = Store(tmp_path, clock=lambda: now[0])
    try:
        store.migrate()
        runner = globals()[case["family"]]
        args = (case, store, now, observed)
        runner(*args, monkeypatch) if runner is network else runner(*args)
    finally:
        store.engine.dispose()
        observed.update(
            family=case["family"],
            wall_ns=time.perf_counter_ns() - wall,
            driver_process_cpu_ns=time.process_time_ns() - cpu,
        )
        record_property("measurements", json.dumps(observed))
