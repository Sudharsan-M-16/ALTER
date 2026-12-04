import json
import sqlite3
from pathlib import Path
from threading import Event

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from alter.api import application
from alter.radar import load_case
from alter.store import Store
from alter.worker import Worker

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures/radar/material-change"


def activate(store):
    key = store.create(load_case(FIXTURE))
    store.activate(key, 1)
    return key


def test_expiry_terminalizes_queued_runs_in_same_pass(tmp_path):
    now = [1000]
    store = Store(tmp_path, clock=lambda: now[0])
    store.migrate()
    key = activate(store)
    runs = [store.enqueue(key, name) for name in ("one", "two", "three")]
    stale = Worker(store).claim()
    assert stale is not None
    now[0] += 1000
    assert Worker(store).claim() is None
    assert {store.inspect(run)["state"] for run in runs} == {"TIMED_OUT"}
    assert not Worker(store).finish(stale, {})


def test_shutdown_leaves_unclaimed_work_for_restart(tmp_path):
    store = Store(tmp_path)
    store.migrate()
    key = activate(store)
    run = store.enqueue(key, "restart")
    stop = Event()
    stop.set()
    Worker(store).drain(should_stop=stop.is_set)
    assert store.inspect(run)["attempts"] == []
    Worker(store).drain()
    assert store.inspect(run)["report"] is not None


def test_scheduler_recovers_from_sqlite_busy(tmp_path, monkeypatch):
    store = Store(tmp_path)
    reached_retry = Event()
    real_tick = store.tick
    attempts = []

    def tick():
        attempts.append(1)
        if len(attempts) == 1:
            error = sqlite3.OperationalError("database is locked")
            error.sqlite_errorcode = sqlite3.SQLITE_BUSY
            raise OperationalError("tick", {}, error)
        reached_retry.set()
        return real_tick()

    monkeypatch.setattr(store, "tick", tick)
    with TestClient(application(store), base_url="http://localhost") as client:
        assert reached_retry.wait(5)
        assert client.get("/api/v1/health").json() == {"scheduler": "running"}


def test_published_report_detects_local_corruption(tmp_path):
    store = Store(tmp_path)
    store.migrate()
    run = store.enqueue(activate(store), "artifact")
    Worker(store).drain()
    assert store.inspect(run)["report"] is not None
    with store.transaction() as sql:
        sql(
            "UPDATE artifacts SET report=? WHERE run_id=?",
            (json.dumps({"status": "UNVERIFIED"}), run),
        )
    with pytest.raises(ValueError, match="integrity"):
        store.inspect(run)
