import pytest
from pydantic import ValidationError

from alter.domain import ARXIV_TITLE_FEED, Scenario
from alter.radar import collect, fake_provider, material, verify
from alter.sources import MAX_BYTES, SourceFailure, acquire, parse_feed
from alter.templates import Request, compile_request


def test_rss_fallback_preserves_title_scope_and_coverage():
    data = compile_request(
        Request(
            mode="research_radar",
            objective="Read research",
            source_mode="public",
            grant_expires_at=2000,
            keyword="*",
        )
    )["case"]
    data["contract"]["source_policy"]["required_sources"] = [ARXIV_TITLE_FEED]
    data["contract"]["baseline_behavior"] = "summarize_current"
    case = Scenario.model_validate(data)
    entries = "".join(
        f"<item><title>Calibration {i}</title><link>https://arxiv.org/abs/2611.{i:05}</link>"
        "<description>This text must not become an abstract.</description></item>"
        for i in range(8)
    )
    payload = f"<rss><channel><title>arXiv</title>{entries}</channel></rss>".encode()
    snap = acquire(ARXIV_TITLE_FEED, [ARXIV_TITLE_FEED], 5, fetch=lambda *_: payload)
    assert snap.status == "ok" and len(snap.items) == 8
    assert all(not item.abstract for item in snap.items)
    rows = collect(snap)
    observed = case.model_copy(update={"snapshots": [snap]})
    selected = material(observed, rows)
    report = verify(observed, rows, fake_provider(selected, "none"))
    assert len(report["findings"]) == 5 and report["status"] == "BASELINE"
    assert "reading_notes" not in report and "Title-only" in report["limitations"][0]
    seen = {ARXIV_TITLE_FEED: {row.item: row.content_hash for row in rows}}
    assert (
        verify(observed.model_copy(update={"previous": seen}), rows, [])["status"]
        == "NO_CHANGE"
    )
    assert (
        verify(case.model_copy(update={"previous": seen}), [], [])["status"]
        == "UNKNOWN"
    )
    data["contract"]["max_findings"] = 6
    with pytest.raises(ValidationError, match="five findings"):
        Scenario.model_validate(data)


def test_large_official_title_feed_ignores_description_but_remains_bounded():
    items = "".join(
        f"<item><title>Calibration {i}</title><link>https://arxiv.org/abs/2611.{i:05}</link>"
        f"<description>{'x' * 2100}</description></item>"
        for i in range(550)
    )
    payload = f"<rss><channel><title>arXiv</title>{items}</channel></rss>".encode()
    assert len(payload) > MAX_BYTES
    with pytest.raises(SourceFailure, match="oversized_response"):
        parse_feed(payload)
    rows = parse_feed(payload, rss_only=True)
    assert len(rows) == 550 and all(not row.abstract for row in rows)
    with pytest.raises(SourceFailure, match="oversized_response"):
        parse_feed(b"x" * (4 * MAX_BYTES + 1), rss_only=True)
