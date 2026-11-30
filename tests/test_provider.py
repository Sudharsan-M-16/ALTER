import json
from pathlib import Path

import httpx
import pytest
from pydantic import ValidationError
from test_gateways import BASE, RSS, live_case

from alter.domain import Scenario
from alter.provider import HostedModel, ProviderSettings
from alter.radar import load_case
from alter.sources import acquire
from alter.store import Store
from alter.worker import Worker

LOCAL = Path(__file__).resolve().parents[1] / "config/local-model.json"


@pytest.mark.parametrize(
    "fault,expected",
    [
        ("none", "VERIFIED"),
        ("fabricated", "UNKNOWN"),
        ("quota", "QUOTA_BLOCKED"),
        ("billing", "DENIED"),
        ("wrong_key", "DENIED"),
        ("unlisted", "DECISION_REQUIRED"),
        ("no_usage", "UNKNOWN"),
        ("no_provider", "DECISION_REQUIRED"),
    ],
)
def test_free_provider_offline(tmp_path, monkeypatch, fault, expected):
    now = [1000]
    store = Store(tmp_path, clock=lambda: now[0])
    store.migrate()
    model = "gemini-3.6-flash"
    data = live_case().model_dump()
    data["contract"].update(hosted_model=model, provider="gemini")
    key = store.create(Scenario.model_validate(data))
    with pytest.raises(ValueError, match="model"):
        store.activate(key, 1, allow_public_feed=True)
    store.activate(key, 1, allow_public_feed=True, allow_model=model)
    monkeypatch.setenv("ALTER_GOOGLE_READ_TOKEN", "synthetic-read")
    monkeypatch.setenv("ALTER_GEMINI_API_KEY", "synthetic-key")
    monkeypatch.setattr("alter.provider.time.time", lambda: 1795996800)
    feed = [RSS]
    monkeypatch.setattr(
        "alter.worker.acquire",
        lambda s, scope, t: acquire(s, scope, t, fetch=lambda *_: feed[0]),
    )
    calls = []

    def request(req):
        if req.url.host == "cloudbilling.googleapis.com":
            return httpx.Response(200, json={"billingEnabled": fault == "billing"})
        if req.url.host == "apikeys.googleapis.com":
            return httpx.Response(
                200,
                json={
                    "keyString": "different"
                    if fault == "wrong_key"
                    else "synthetic-key"
                },
            )
        assert req.url.host == "generativelanguage.googleapis.com"
        if req.method == "GET":
            return httpx.Response(
                200,
                json={
                    "name": "models/" + model,
                    "supportedGenerationMethods": []
                    if fault == "unlisted"
                    else ["generateContent"],
                },
            )
        body = json.loads(req.content)
        calls.append(body)
        assert not any(k in body for k in ("tools", "cachedContent"))
        records = json.loads(body["contents"][0]["parts"][0]["text"])
        if fault == "quota":
            return httpx.Response(429)
        order = [r["index"] for r in records]
        if fault == "fabricated":
            order[0] = 999999
        part = {"text": json.dumps({"order": order})}
        result = {
            "candidates": [{"finishReason": "STOP", "content": {"parts": [part]}}],
            "usageMetadata": {"promptTokenCount": 100, "totalTokenCount": 120},
        }
        if fault == "no_usage":
            del result["usageMetadata"]
        return httpx.Response(200, json=result)

    values = json.loads(LOCAL.read_text())
    values.update(
        provider="gemini", model=model, project_number="12345", key_id="test-key"
    )
    provider = HostedModel(
        ProviderSettings.model_validate(values), transport=httpx.MockTransport(request)
    )
    worker = Worker(store, provider=None if fault == "no_provider" else provider)
    first = store.enqueue(key, "first")
    worker.drain()
    assert store.inspect(first)["state"] == "BASELINE" and not calls
    now[0] += 3600
    feed[0] = RSS.replace(b"Reliability paper", b"Changed reliability paper")
    feed[0] = feed[0].replace(
        b"</channel>",
        b"<item><title>Additional reliability result</title>"
        b"<link>https://arxiv.org/abs/2601.00002</link></item></channel>",
    )
    change = store.enqueue(key, "changed")
    worker.drain()
    state = store.inspect(change)
    assert state["state"] == expected
    assert bool(calls) == (fault in {"none", "quota", "no_usage", "fabricated"})
    if fault == "none":
        assert state["report"]["cost_microusd"] == 0
        assert state["model_attempts"][0]["output_tokens"] == 20


def test_zero_money_and_private_input():
    settings = json.loads(LOCAL.read_text())
    for name in ("per_run_microusd", "daily_microusd", "monthly_microusd"):
        with pytest.raises(ValueError, match="zero expenditure"):
            HostedModel(ProviderSettings.model_validate({**settings, name: 1}))
    data = load_case(BASE).model_dump()
    data["contract"].update(provider="gemini", hosted_model="gemini-3.6-flash")
    with pytest.raises(ValidationError):
        Scenario.model_validate(data)


def test_local_cloud_alias_rejected():
    from alter.provider import ProviderStop

    cfg = ProviderSettings.model_validate_json(LOCAL.read_bytes())

    def handler(req):
        data = (
            {"models": [{"name": cfg.model}]}
            if req.method == "GET"
            else {"remote_host": "cloud"}
        )
        return httpx.Response(200, json=data)

    adapter = HostedModel(cfg, transport=httpx.MockTransport(handler))
    with adapter._client() as client, pytest.raises(ProviderStop, match="DENIED"):
        adapter.discover(client)
