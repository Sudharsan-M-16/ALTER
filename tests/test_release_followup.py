import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest

from alter.draft import assisted_draft
from alter.provider import ProviderStop
from alter.templates import Request, compile_request


def test_model_cannot_authorize_cloud_compilation():
    provider = SimpleNamespace(config=SimpleNamespace(provider="gemini"))
    with pytest.raises(ProviderStop, match="DENIED"):
        assisted_draft(Request(objective="Watch AI papers"), provider, None)


def test_format_mission_binds_only_approved_sources():
    req = Request(
        mode="decision_mission",
        objective="Choose an append-only format.",
        workload="Append event records.",
        options=["json", "jsonl"],
        criteria=["line_delimited_records"],
        source_mode="public",
        grant_expires_at=2000,
    )
    assert compile_request(req)["case"]["contract"]["source_policy"][
        "required_sources"
    ] == ["json", "jsonl"]
    assert (
        compile_request(req.model_copy(update={"options": ["json", "foreign"]}))[
            "status"
        ]
        == "needs_input"
    )


def test_review_requires_each_independent_decision(tmp_path):
    path = Path(__file__).resolve().parents[1] / "research/alterbench/run.py"
    spec = importlib.util.spec_from_file_location("bench", path)
    bench = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bench)
    source = tmp_path / "synthetic.jsonl"
    source.write_text('{"id":"a"}\n{"id":"b"}\n')
    assert not bench.completed_review({"labels_approved": True}, source)
    decisions = {"a": {"decision": "agree"}, "b": {"decision": "disagree"}}
    assert not bench.completed_review({"decisions": decisions}, source)
    decisions["b"]["decision"] = "agree"
    assert bench.completed_review({"decisions": decisions}, source)
