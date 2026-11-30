import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
import pytest

from alter.budget import Ledger
from alter.domain import Scenario
from alter.radar import load_case
from alter.sources import MAX_BYTES, SourceFailure, acquire, read_public_feed
from alter.store import Store
from alter.worker import Worker

BASE = Path(__file__).resolve().parents[1] / "fixtures/radar/material-change"
RSS = b"""<rss><channel><title>cs.DC</title><item><title>Reliability paper</title>
<link>https://arxiv.org/abs/2601.00001</link></item></channel></rss>"""


def live_case():
    data = load_case(BASE).model_dump()
    data.update(source_mode="live_feed", snapshots=[], previous={})
    data["contract"]["source_policy"] = {
        "required_sources": ["arxiv_cs_dc"],
        "allowed_tools": ["feed_read"],
        "grant_expires_at": 10000,
    }
    return Scenario.model_validate(data)


def mock_read(handler, resolve=lambda _: ["93.184.216.34"]):
    return read_public_feed(
        "arxiv_cs_dc",
        {"arxiv_cs_dc"},
        5,
        resolve=resolve,
        transport=httpx.MockTransport(handler),
    )


def test_pinned_tls_and_identity():
    def handler(request):
        assert request.url.host == "93.184.216.34"
        assert (
            request.headers["host"]
            == request.extensions["sni_hostname"]
            == "rss.arxiv.org"
        )
        assert request.headers["accept-encoding"] == "identity"
        return httpx.Response(200, stream=httpx.ByteStream(RSS))

    assert mock_read(handler) == RSS


@pytest.mark.parametrize(
    "ip", ["127.0.0.1", "::1", "169.254.169.254", "10.2.3.4", "224.1.2.3"]
)
def test_destination_policy_before_connection(ip):
    with pytest.raises(SourceFailure, match="destination_denied"):
        mock_read(
            lambda _: pytest.fail("opened a connection"),
            lambda _: ["93.184.216.34", ip],
        )


@pytest.mark.parametrize(
    "status,size,error",
    [(302, 0, "http_302"), (429, 0, "http_429"), (200, MAX_BYTES + 1, "oversized")],
)
def test_response_bounds(status, size, error):
    with pytest.raises(SourceFailure, match=error):
        mock_read(
            lambda _: httpx.Response(
                status,
                headers={"Location": "https://example.org"},
                stream=httpx.ByteStream(b"x" * size),
            )
        )


def test_missing_grant_and_bad_feed():
    assert (
        acquire("arxiv_cs_dc", [], 2, fetch=lambda *_: pytest.fail()).failure_reason
        == "scope_denied"
    )
    for data in (
        b"oops",
        b"<rss/>",
        RSS.replace(b"https://arxiv.org", b"https://example.org"),
    ):
        assert (
            acquire(
                "arxiv_cs_dc",
                ["arxiv_cs_dc"],
                2,
                fetch=lambda *_, payload=data: payload,
            ).status
            == "unavailable"
        )


def test_feed_end_to_end(tmp_path, monkeypatch):
    now = [1000]
    store = Store(tmp_path, clock=lambda: now[0])
    store.migrate()
    key = store.create(live_case())
    with pytest.raises(ValueError, match="permission"):
        store.activate(key, 1)
    store.activate(key, 1, allow_public_feed=True)
    data = [RSS]
    calls = []

    def retrieve(source, approved, timeout):
        calls.append(source)
        return acquire(source, approved, timeout, fetch=lambda *_: data[0])

    monkeypatch.setattr("alter.worker.acquire", retrieve)

    def one(slot):
        run = store.enqueue(key, slot)
        Worker(store).drain()
        return store.inspect(run)["report"]

    result = one("first")
    assert result["status"] == "BASELINE"
    assert result["evidence"][0]["uri"] == "https://arxiv.org/abs/2601.00001"
    assert one("rate-limit")["status"] == "UNKNOWN"
    now[0] += 3600
    data[0] = RSS.replace(b"Reliability paper", b"Revised reliability paper")
    assert one("changed")["status"] == "VERIFIED"
    now[0] += 3600
    assert one("known")["status"] == "NO_CHANGE"
    now[0] = 20000
    assert one("expired")["status"] == "UNKNOWN"
    assert len(calls) == 3


def model_work(store, case):
    key = store.create(case)
    store.activate(key, 1)
    store.enqueue(key, "one")
    worker = Worker(store, 60)
    while True:
        work = worker.claim()
        assert work
        if work.task.capability == "synthesize":
            return work
        worker.finish(work, worker.execute(work))


def test_concurrent_reservations_and_unknown(tmp_path):
    store = Store(tmp_path, clock=lambda: 1000, max_run_microusd=100)
    store.migrate()
    data = load_case(BASE).model_dump()
    data["contract"]["limits"]["budget_microusd"] = 100
    case = Scenario.model_validate(data)
    one, two = model_work(store, case), model_work(store, case)
    ledger = Ledger(store, 100)
    barrier = threading.Barrier(2)

    def reserve(work):
        barrier.wait()
        try:
            return ledger.reserve(work, 70)
        except ValueError:
            return None

    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(reserve, (one, two)))
    assert sum(r is not None for r in results) == 1
    winner = next(r for r in results if r)
    loser = (one, two)[results.index(None)]
    ledger.unknown(winner)
    with pytest.raises(ValueError, match="limit"):
        ledger.reserve(loser, 40)
    ledger.settle(winner, 20)
    ledger.settle(winner, 20)
    with pytest.raises(ValueError, match="conflicting"):
        ledger.settle(winner, 21)
    assert ledger.reserve(loser, 70)


def test_run_budget_and_revoked_authority(tmp_path):
    store = Store(tmp_path, clock=lambda: 1000)
    store.migrate()
    work = model_work(store, load_case(BASE))
    ledger = Ledger(store, 100)
    with pytest.raises(ValueError, match="limit"):
        ledger.reserve(work, 1)
    store.pause(work.contract_id)
    with pytest.raises(ValueError, match="authorized"):
        ledger.reserve(work, 1)
