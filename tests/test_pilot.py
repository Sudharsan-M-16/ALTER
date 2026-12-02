from pathlib import Path

import pytest

from alter.brief import fingerprint
from alter.domain import Scenario, SourceSnapshot
from alter.radar import collect, fake_provider, material, verify
from alter.sources import SourceFailure, parse_feed


def test_abstract_digest_cap_change_and_incomplete_coverage():
    case = Scenario.model_validate_json(
        (
            Path(__file__).resolve().parents[1]
            / "research/experiments/personal-pilot-001/contract.json"
        ).read_bytes()
    )
    snap = SourceSnapshot(
        source="arxiv_ai_pilot",
        status="ok",
        observed_at="2026-11-30T00:00:00Z",
        items=[
            {
                "id": f"paper_{i}",
                "excerpt": f"Calibration study {i}",
                "source_uri": f"https://arxiv.org/abs/2601.0000{i}",
                "abstract": "We study distribution shift and confidence calibration.",
            }
            for i in range(7)
        ],
    )

    def report(snaps, prev):
        c = case.model_copy(update={"snapshots": snaps, "previous": prev})
        rows = [e for s in snaps for e in collect(s)]
        return verify(c, rows, fake_provider(material(c, rows), "none"))

    first = report([snap], {})
    assert first["status"] == "BASELINE" and len(first["reading_notes"]) == 5
    card = first["reading_notes"][0]
    assert "Title signals: MedShift." in card["why_read"]
    assert "Abstract only" in card["basis"]
    assert "reliability plot" in card["activity"]
    history = {snap.source: {i.id: fingerprint(i) for i in snap.items}}
    assert report([snap], history)["status"] == "NO_CHANGE"
    assert report([], history)["status"] == "UNKNOWN"
    revised = snap.items[0].model_copy(
        update={"abstract": "We propose a new calibration estimator."}
    )
    assert (
        report([snap.model_copy(update={"items": [revised]})], history)["status"]
        == "VERIFIED"
    )
    with pytest.raises(SourceFailure):
        parse_feed(
            b"<rss><channel><title>test</title></channel></rss>", research_brief=True
        )
