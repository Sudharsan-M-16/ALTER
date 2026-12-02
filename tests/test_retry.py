import json
from datetime import UTC, datetime
from pathlib import Path

import pytest
from test_gateways import live_case

from alter.domain import Scenario, SourceSnapshot
from alter.radar import load_case
from alter.sources import acquire_workflow, retry_delay
from alter.store import Store
from alter.worker import Worker


@pytest.mark.parametrize(
    "status,delay,wait", [("http_503", None, 60), ("http_429", 90, 90)]
)
def test_transient_read_waits_for_source_window_survives_restart(
    tmp_path, monkeypatch, status, delay, wait
):
    now = [1000]
    store = Store(tmp_path, clock=lambda: now[0])
    store.migrate()
    data = live_case().model_dump()
    data["contract"]["source_policy"]["required_sources"] = ["arxiv_recent_dc"]
    data["contract"]["limits"]["deadline_seconds"] = 180
    key = store.create(Scenario.model_validate(data))
    store.activate(key, 1, allow_public_feed=True)
    run = store.enqueue(key, "test")
    calls = []

    def flaky(source, scope, timeout):
        calls.append(now[0])
        return SourceSnapshot(
            source=source,
            status="unavailable" if len(calls) == 1 else "ok",
            items=[],
            observed_at="2026-11-29T00:00:00Z",
            failure_reason=status if len(calls) == 1 else None,
            retry_after_seconds=delay if len(calls) == 1 else None,
        )

    monkeypatch.setattr("alter.worker.acquire", flaky)
    Worker(store).drain()
    assert store.inspect(run)["state"] == "OPEN"
    now[0] += wait - 1
    reopened = Store(tmp_path, clock=lambda: now[0])
    reopened.migrate()
    Worker(reopened).drain()
    assert len(calls) == 1
    now[0] += 1
    Worker(reopened).drain()
    state = reopened.inspect(run)
    assert calls == [1000, 1000 + wait] and state["state"] == "BASELINE"
    assert [
        (a["attempt"], a["state"]) for a in state["attempts"] if a["node"] == "read_0"
    ] == [(1, "TRANSIENT"), (2, "DONE")]


def test_retry_after_accepts_seconds_and_http_date():
    now = datetime(2026, 12, 2, 11, 0, 0, tzinfo=UTC)
    assert retry_delay("90", now) == 90
    assert retry_delay("Wed, 02 Dec 2026 11:02:00 GMT", now) == 120
    assert retry_delay("bad header", now) is None


def test_revocation_between_repository_requests():
    case = load_case(
        Path(__file__).resolve().parents[1] / "fixtures/steward/project-updates"
    )
    calls = []

    def fixture(url, timeout):
        calls.append(url)
        return json.dumps(
            {"private": False, "full_name": "octocat/Hello-World"}
        ).encode()

    result = acquire_workflow(
        case.contract, "github", 10, read=fixture, authorize=lambda: not calls
    )
    assert len(calls) == 1 and result.failure_reason == "scope_denied"
