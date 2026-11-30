import hashlib
import json
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from sqlalchemy.exc import IntegrityError

from alter.radar import load_case
from alter.store import Store
from alter.worker import Worker

CASES = Path(__file__).resolve().parents[1] / "fixtures/radar"


@pytest.fixture
def durable(tmp_path):
    clock = [1000]
    store = Store(tmp_path / "state", clock=lambda: clock[0])
    store.migrate()
    key = store.create(load_case(CASES / "material-change"))
    yield store, key, clock
    store.engine.dispose()


def active(durable):
    store, key, clock = durable
    store.activate(key, 1)
    run = store.enqueue(key, "test")
    return store, key, clock, run


def test_versions(durable):
    store, key, _ = durable
    with pytest.raises(ValueError, match="active"):
        store.enqueue(key, "test")
    store.activate(key, 1)
    run = store.enqueue(key, "one")
    assert store.revise(key, load_case(CASES / "missing-source")) == 2
    assert store.inspect(run)["version"] == 1
    with pytest.raises(ValueError, match="stale"):
        store.activate(key, 1)
    with pytest.raises(IntegrityError), store.transaction() as sql:
        sql("UPDATE versions SET hash='tampered' WHERE contract_id=?", (key,))
    store.activate(key, 2)
    assert store.inspect(run)["state"] == "CANCELED"


def test_dedup_and_latest_due(durable):
    store, key, clock, first = active(durable)
    with ThreadPoolExecutor(6) as pool:
        assert set(pool.map(lambda _: store.enqueue(key, "test"), range(12))) == {first}
    clock[0] += 3 * 3600 + 1
    (scheduled,) = store.tick()
    assert store.inspect(scheduled)["slot"] == "utc/11800"
    assert store.tick() == []
    store.pause(key)
    clock[0] += 3600
    assert store.tick() == []


@pytest.mark.parametrize("action", ["pause", "cancel"])
def test_stop_fences_inflight(durable, action):
    store, key, _, run = active(durable)
    worker = Worker(store)
    work = worker.claim()
    if action == "pause":
        store.pause(key)
    else:
        store.cancel(run)
    assert not worker.finish(work, worker.execute(work))
    assert worker.claim() is None
    assert store.inspect(run)["report"] is None


def test_lease_fencing_and_limits(durable):
    store, _, clock, run = active(durable)
    worker = Worker(store, 2)
    first = worker.claim()
    clock[0] += 2
    retry = worker.claim()
    assert first.task == retry.task and first.owner != retry.owner
    assert not worker.finish(first, worker.execute(first))
    clock[0] += 2
    assert worker.claim() is None
    assert store.inspect(run)["state"] == "FAILED"


def test_deadline(durable):
    store, _, clock, run = active(durable)
    clock[0] += 60
    assert Worker(store).claim() is None
    assert store.inspect(run)["state"] == "TIMED_OUT"


def test_parallel_and_checkpoint(durable):
    store, key, _, run = active(durable)
    gate = threading.Barrier(2, timeout=5)

    class ObservedWorker(Worker):
        def execute(self, work):
            if work.task.capability == "fixture_read":
                gate.wait()
            return super().execute(work)

    ObservedWorker(store).drain()
    first = store.inspect(run)
    assert first["state"] == "VERIFIED"
    assert len(first["attempts"]) == 4
    second = store.enqueue(key, "two")
    Worker(store).drain()
    assert store.inspect(second)["state"] == "NO_CHANGE"


@pytest.mark.parametrize("stage", ["after_task", "after_rename"])
def test_process_death_and_restart(durable, stage):
    store, _, clock, run = active(durable)
    code = """
import os,sys
from pathlib import Path
from alter.store import Store
from alter.worker import Worker
store = Store(Path(sys.argv[1]), clock=lambda: 1000)
worker = Worker(store, 2)
if sys.argv[2] == 'after_task':
    worker.step()
    os._exit(47)
publish = worker.publish_file
def crash(payload):
    publish(payload)
    os._exit(47)
worker.publish_file = crash
while worker.step():
    pass
"""
    crashed = subprocess.run(
        [sys.executable, "-c", code, str(store.directory), stage],
        timeout=20,
        check=False,
    )
    assert crashed.returncode == 47
    before = store.inspect(run)
    assert before["state"] == "OPEN" and before["report"] is None
    finished = {a["node"] for a in before["attempts"] if a["state"] == "DONE"}
    assert finished
    clock[0] += 3
    reopened = Store(store.directory, clock=lambda: clock[0])
    reopened.migrate()
    Worker(reopened, 2).drain()
    state = reopened.inspect(run)
    assert state["state"] == "VERIFIED"
    for node in finished:
        assert sum(a["node"] == node for a in state["attempts"]) == 1
    with reopened.transaction() as sql:
        (digest,) = (
            sql("SELECT digest FROM artifacts WHERE run_id=?", (run,)).scalars().all()
        )
    obj = reopened.directory / "objects" / digest
    assert hashlib.sha256(obj.read_bytes()).hexdigest() == digest
    assert json.loads(obj.read_bytes()) == state["report"]
    assert list(obj.parent.iterdir()) == [obj]
    reopened.engine.dispose()
