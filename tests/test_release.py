from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from alter.api import application
from alter.domain import Scenario
from alter.provider import ProviderSettings, ProviderStop
from alter.quota import Quota
from alter.radar import load_case
from alter.store import Store
from alter.worker import Worker

BASE = Path(__file__).resolve().parents[1]


def test_default_financial_limits_on_every_store_entry(tmp_path):
    case = load_case(BASE / "fixtures/radar/material-change")
    data = case.model_dump()
    data["contract"]["limits"]["budget_microusd"] = 1
    costly = Scenario.model_validate(data)
    store = Store(tmp_path)
    store.migrate()
    with pytest.raises(ValueError, match="monetary"):
        store.create(costly)
    key = store.create(case)
    with pytest.raises(ValueError, match="monetary"):
        store.revise(key, costly)


def test_anonymous_quota_survives_delete_and_expires(tmp_path):
    case = load_case(BASE / "fixtures/radar/material-change")
    now = [1000]
    cfg = ProviderSettings.model_validate_json(
        (BASE / "config/local-model.json").read_bytes()
    ).model_copy(update={"requests_per_day": 1})
    store = Store(tmp_path, clock=lambda: now[0])
    store.migrate()

    def ready():
        key = store.create(case)
        store.activate(key, 1)
        store.enqueue(key, "one")
        worker = Worker(store)
        while True:
            work = worker.claim()
            if work.task.capability == "synthesize":
                return key, work
            worker.finish(work, worker.execute(work))

    first, work = ready()
    Quota(store).reserve(work, cfg, "test")
    store.delete(first)
    with store.transaction() as sql:
        assert sql("SELECT count(*) FROM quota_entries").scalar_one() == 0
        assert sql("SELECT calls FROM retired_quota").scalar_one() == 1
    second, work = ready()
    with pytest.raises(ProviderStop, match="QUOTA_BLOCKED"):
        Quota(store).reserve(work, cfg, "test")
    store.delete(second)
    now[0] += 86401
    _, work = ready()
    assert Quota(store).reserve(work, cfg, "test")
    with store.transaction() as sql:
        assert sql("SELECT count(*) FROM retired_quota").scalar_one() == 0


def test_manual_time_requires_observation_and_deletes_with_run(tmp_path):
    store = Store(tmp_path)
    with TestClient(
        application(store, background=False), base_url="http://localhost"
    ) as client:
        client.headers.update(
            {
                "origin": "http://localhost",
                "x-alter-csrf": client.get("/api/v1/session").json()["csrf"],
            }
        )
        key = store.create(load_case(BASE / "fixtures/radar/material-change"))
        store.activate(key, 1)
        run = store.enqueue(key, "manual")
        assert not store.inspect(run)["attention"]
        for category, seconds in (
            ("manual_baseline", 60),
            ("review", 80),
            ("repair", 10),
        ):
            r = client.post(
                "/api/v1/runs/" + run + "/attention",
                json={"category": category, "seconds": seconds},
            )
            assert r.status_code == 200
        samples = store.inspect(run)["attention"]
        assert (
            sum(
                s["seconds"] if s["category"] == "manual_baseline" else -s["seconds"]
                for s in samples
            )
            == -30
        )
        store.delete(key)
        assert client.get("/api/v1/usage").json()["reported_attention"] == []


def test_no_sensitive_cloud_path_for_repository():
    data = load_case(BASE / "fixtures/steward/project-updates").model_dump()
    data.update(source_mode="live_repo", snapshots=[], previous={})
    data["contract"].update(provider="gemini", hosted_model="gemini-3.6-flash")
    data["contract"]["source_policy"].update(
        allowed_tools=["github_read"], grant_expires_at=2000
    )
    with pytest.raises(ValueError, match="cloud inference"):
        Scenario.model_validate(data)


def test_single_eligible_finding_skips_model_ranking(tmp_path):
    case = load_case(BASE / "fixtures/radar/material-change")
    data = case.model_dump()
    data["contract"].update(provider="ollama", hosted_model="mistral:latest")
    store = Store(tmp_path)
    store.migrate()
    key = store.create(Scenario.model_validate(data))
    store.activate(key, 1, allow_model="mistral:latest")
    run = store.enqueue(key, "singleton")
    Worker(store).drain()
    result = store.inspect(run)
    assert result["state"] == "VERIFIED"
    assert len(result["report"]["findings"]) == 1
    assert result["model_attempts"] == []
