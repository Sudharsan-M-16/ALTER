import json

import pytest
from fastapi.testclient import TestClient

from alter.api import application
from alter.attention import notify
from alter.domain import Scenario
from alter.radar import load_case, run
from alter.sources import acquire_workflow
from alter.store import Store
from alter.templates import EXAMPLES, ROOT
from alter.worker import Worker


@pytest.fixture
def app(tmp_path):
    store = Store(tmp_path)
    with TestClient(
        application(store, background=False), base_url="http://localhost:8765"
    ) as client:
        token = client.get("/api/v1/session").json()["csrf"]
        client.headers.update(
            {"Origin": "http://localhost:8765", "X-Alter-CSRF": token}
        )
        yield client, store


def test_security(app):
    client, _ = app
    for header in (
        {"Origin": "https://example.org"},
        {"X-Alter-CSRF": "wrong"},
        {"Sec-Fetch-Site": "cross-site"},
    ):
        assert (
            client.post("/api/v1/contracts", headers=header, json={}).status_code == 403
        )
    assert (
        client.get("/api/v1/export", headers={"Host": "foreign.invalid"}).status_code
        == 400
    )
    assert client.get("/api/v1/health").headers["X-Content-Type-Options"] == "nosniff"


def test_inbox_places_open_review_before_newer_deliverable(app):
    client, store = app
    case = load_case(ROOT / "fixtures" / EXAMPLES["research_radar"])
    contract = store.create(case)
    store.activate(contract, 1)
    first = store.enqueue(contract, "needs-review")
    second = store.enqueue(contract, "deliverable")
    with store.transaction() as sql:
        notify(sql, store.now(), first, "UNKNOWN")
        notify(sql, store.now() + 1, second, "VERIFIED")
    decisions = client.get("/api/v1/decisions").json()
    assert [d["run_id"] for d in decisions] == [first, second]
    assert (
        client.get(f"/api/v1/runs/{first}").json()["metrics"][
            "current_review_decisions"
        ]
        == 1
    )


def test_compile_missing_and_inert(app):
    client, store = app
    path = "/api/v1/contracts"
    result = client.post(
        path + "/compile",
        json={"mode": "decision_mission", "objective": "Compare my options."},
    ).json()
    assert set(result["fields"]) == {"criteria", "options", "workload"}
    compiled = client.post(
        path + "/compile",
        json={
            "mode": "research_radar",
            "objective": "Study reliability",
            "keyword": "reliability",
        },
    ).json()
    key = client.post(path, json=compiled["case"]).json()["id"]
    assert store.tick() == []
    assert (
        client.post(path + "/" + key + "/run", json={"request_key": "bad"}).status_code
        == 409
    )
    assert (
        client.get(path + "/" + key).json()["versions"][0]["case"]["contract"][
            "objective"
        ]
        == "Study reliability"
    )


@pytest.mark.parametrize("mode", list(EXAMPLES))
def test_cli_api_parity_and_full_lifecycle(app, mode):
    client, store = app
    case = load_case(ROOT / "fixtures" / EXAMPLES[mode])
    key = client.post("/api/v1/contracts", json=case.model_dump()).json()["id"]
    path = "/api/v1/contracts/" + key
    assert client.post(path + "/activate", json={"version": 1}).status_code == 200
    run_id = client.post(path + "/run", json={"request_key": "example"}).json()["id"]
    Worker(store).drain()
    artifact = client.get("/api/v1/runs/" + run_id + "/artifacts").json()
    offline = run(case)
    assert {
        k: v for k, v in artifact["json"].items() if k != "route_reasons"
    } == offline
    assert artifact["json"]["status"] == "VERIFIED"
    if mode == "decision_mission":
        assert store.tick() == []
        assert "postgresql" in artifact["json"]["recommendation"]
    decision = client.get("/api/v1/decisions").json()[0]
    assert (
        client.post("/api/v1/decisions/" + decision["id"] + "/resolve").status_code
        == 200
    )

    def propose(detail, run):
        return client.post(
            "/api/v1/artifacts/" + run + "/feedback", json={"detail": detail}
        ).json()["id"]

    rejected = propose("compact", run_id)
    client.post(
        "/api/v1/feedback/" + rejected + "/resolve", json={"accept": False}
    ).raise_for_status()
    assert len(client.get(path).json()["versions"]) == 1
    change = propose("compact", run_id)
    stale = propose("compact", run_id)
    assert (
        client.post(
            "/api/v1/feedback/" + change + "/resolve", json={"accept": True}
        ).json()["version"]
        == 2
    )
    assert (
        client.post(
            "/api/v1/feedback/" + stale + "/resolve", json={"accept": True}
        ).status_code
        == 409
    )
    two = client.post(path + "/run", json={"request_key": "next"}).json()["id"]
    Worker(store).drain()
    assert store.inspect(two)["report"]["report_detail"] == "compact"
    undo = propose("standard", two)
    assert (
        client.post(
            "/api/v1/feedback/" + undo + "/resolve", json={"accept": True}
        ).json()["version"]
        == 3
    )
    before, after = (
        client.get(path).json()["versions"][2],
        client.get(path).json()["versions"][0],
    )
    assert before["hash"] == after["hash"]
    assert client.get("/api/v1/usage").json()["caps_microusd"] == {
        "per_run": 0,
        "daily": 0,
        "monthly": 0,
    }
    assert len(client.get("/api/v1/export").json()["artifacts"]) == 2
    client.post(path + "/pause").raise_for_status()
    assert client.delete(path + "?confirm=wrong").status_code == 409
    assert client.delete(path + "?confirm=" + key).status_code == 200
    assert not client.get("/api/v1/contracts").json()
    assert not list((store.directory / "objects").iterdir())


def test_conflict_and_unknown_criteria():
    data = load_case(ROOT / "fixtures" / EXAMPLES["decision_mission"]).model_dump()
    data["snapshots"][0]["items"].append(
        {**data["snapshots"][0]["items"][0], "id": "second", "assessment": "meets"}
    )
    output = run(Scenario.model_validate(data))
    assert output["status"] == "DECISION_REQUIRED"
    assert any(c["assessment"] == "conflict" for c in output["matrix"])
    data["contract"]["mission"]["criteria"].append("unmeasured_latency")
    assert any(
        c["assessment"] == "unknown"
        for c in run(Scenario.model_validate(data))["matrix"]
    )


def test_repository_scope_and_window():
    contract = load_case(ROOT / "fixtures" / EXAMPLES["repository_steward"]).contract

    def read(url, timeout):
        base = "https://api.github.com/repos/octocat/Hello-World"
        assert url.startswith(base)
        if url == base:
            response = {"private": False, "full_name": contract.repository.slug}
        elif "/issues?" in url:
            response = [
                {
                    "number": 12,
                    "state": "closed",
                    "pull_request": {},
                    "title": "Reviewed fixture",
                    "updated_at": "test-time",
                }
            ]
        else:
            response = [{"sha": "a" * 40, "commit": {"message": "Synthetic revision"}}]
        return json.dumps(response).encode()

    snap = acquire_workflow(contract, "github", 5, read=read)
    assert snap.status == "ok" and snap.items[0].source_uri.endswith("/pull/12")
    assert snap.items[1].source_uri.endswith("/" + "a" * 40)
    denied = acquire_workflow(contract, "unapproved", 5, read=lambda *_: pytest.fail())
    assert denied.failure_reason == "scope_denied"
    denied = acquire_workflow(
        contract, "github", 5, read=lambda *_: b'{"private":true}'
    )
    assert denied.failure_reason == "scope_denied"


def test_document_adapter_rejects_missing_passage():
    contract = load_case(ROOT / "fixtures" / EXAMPLES["decision_mission"]).contract
    assert (
        acquire_workflow(
            contract, "sqlite", 5, read=lambda *_: b"<p>changed source</p>"
        ).status
        == "unavailable"
    )
