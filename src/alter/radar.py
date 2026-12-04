"""Deterministic, extractive Research Radar. No network or environment credentials."""

import hashlib
import html
import json
import re
from pathlib import Path

from .domain import (
    ARXIV_TITLE_FEED,
    Claim,
    Evidence,
    Scenario,
    SourceSnapshot,
    research_plan,
)


def canonical(value: object) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_case(directory: Path) -> Scenario:
    return Scenario.model_validate_json((directory / "scenario.json").read_bytes())


def collect(snapshot: SourceSnapshot | None) -> list[Evidence]:
    if snapshot is None or snapshot.status != "ok":
        return []
    return [
        Evidence(
            id=f"{snapshot.source}/{item.id}",
            source=snapshot.source,
            item=item.id,
            uri=item.source_uri or f"fixture://{snapshot.source}/{item.id}",
            observed_at=snapshot.observed_at,
            content_hash=sha(item.excerpt.encode()),
            excerpt=item.excerpt,
        )
        for item in snapshot.items
    ]


def material(case: Scenario, evidence: list[Evidence]) -> dict[str, Evidence]:
    if case.contract.mission:
        return {e.id: e for e in evidence}
    changes = {
        row.id: row
        for row in evidence
        if (
            row.source in case.previous
            or case.contract.baseline_behavior == "summarize_current"
        )
        and (
            case.contract.research_brief
            or case.previous.get(row.source, {}).get(row.item) != row.content_hash
        )
        and (
            case.contract.materiality_keyword == "*"
            or case.contract.materiality_keyword.casefold() in row.excerpt.casefold()
        )
    }
    if case.contract.research_brief:
        from .brief import prioritize

        return prioritize(case, changes)
    if case.contract.source_policy.required_sources == [ARXIV_TITLE_FEED]:
        from .brief import prioritize

        return prioritize(case, changes, titles_allowed=True)
    return changes


def fake_provider(required: dict[str, Evidence], fault: str) -> list[Claim]:
    claims = [Claim(evidence_id=row.id, text=row.excerpt) for row in required.values()]
    if fault == "unknown_id":
        claims.append(
            Claim(
                evidence_id="unretrieved/item", text="Synthetic unsupported assertion"
            )
        )
    if fault == "unsupported" and claims:
        claims[0] = Claim(
            evidence_id=claims[0].evidence_id, text="Synthetic unsupported assertion"
        )
    return claims[1:] if fault == "omit" else claims


def verify(case: Scenario, evidence: list[Evidence], claims: list[Claim]) -> dict:
    required = material(case, evidence)
    accepted = {}
    issues = []
    for claim in claims:
        source = required.get(claim.evidence_id)
        if (
            source is None
            or source.excerpt != claim.text
            or sha(claim.text.encode()) != source.content_hash
        ):
            issues.append(f"unsupported citation: {claim.evidence_id}")
        else:
            accepted[source.id] = claim.model_dump()
    for missing in sorted(required.keys() - accepted.keys()):
        issues.append(f"missing material finding: {missing}")
    successful = {snap.source for snap in case.snapshots if snap.status == "ok"}
    unavailable = {
        snap.source: snap.failure_reason
        for snap in case.snapshots
        if snap.status != "ok"
    }
    for missing in sorted(
        set(case.contract.source_policy.required_sources) - successful
    ):
        reason = unavailable.get(missing)
        guidance = {
            "http_403": "access denied by source; review the approved feed before requesting a retry",
            "http_429": "source rate limit; wait for its cooldown",
            "oversized_response": "response exceeded the approved byte limit",
            "too_many_items": "response exceeded the approved item limit",
            "timeout": "the approved source did not respond before its read deadline",
        }.get(reason)
        issue = f"required source unavailable: {missing}"
        issues.append(f"{issue} ({guidance})" if guidance else issue)
    baselines = sorted(successful - case.previous.keys())
    if issues:
        status = "PARTIAL" if accepted else "UNKNOWN"
    elif baselines and all(required[k].source in baselines for k in accepted):
        status = "BASELINE"
    elif accepted:
        status = "VERIFIED"
    elif baselines:
        status = "BASELINE"
    else:
        status = "NO_CHANGE"
    limits_note = (
        "Synthetic snapshots."
        if case.source_mode == "fixture"
        else "Public observations within the contract's bounded source window."
    )
    report = {
        "status": status,
        "workflow": case.contract.mode,
        "mode": case.source_mode,
        "provider": "deterministic-extractive-v1",
        "case": case.id,
        "snapshot_sha256": sha(canonical(case.model_dump())),
        "contract_sha256": sha(canonical(case.contract.model_dump())),
        "baseline_sources": [] if case.contract.mission else baselines,
        "findings": list(accepted.values()),
        "evidence": [row.model_dump() for row in evidence],
        "issues": issues,
        "coverage": [
            {
                "source": s.source,
                "status": s.status,
                "reason": s.failure_reason,
                "observed_at": s.observed_at,
            }
            for s in case.snapshots
        ],
        "cost_microusd": 0,
        "limitations": [limits_note, "Exact excerpts and keyword materiality only."],
    }
    report["report_detail"] = case.contract.report_detail
    if case.contract.source_policy.required_sources == [ARXIV_TITLE_FEED]:
        report["limitations"] = [
            "Title-only discovery from the separately approved arXiv category RSS window.",
            "No abstracts or full papers were analyzed. Any change status applies to this RSS feed only; the Atom search is separate.",
        ]
    if case.contract.research_brief:
        from .brief import cards

        report["reading_notes"] = cards(case, accepted)
        report["limitations"] = [
            "Most recent 40 entries across five arXiv categories; keyword overlap ranks project relevance. Abstract-based reading notes."
        ]
    if case.contract.repository:
        report["repository"] = case.contract.repository.slug
        report["limitations"] = [
            "Scope is the contract's bounded observation window of issues, PRs and commits."
        ]
    if case.contract.mission:
        from .missions import comparison

        comparison(case, report)
    return report


def run(case: Scenario) -> dict:
    if case.source_mode != "fixture" or case.contract.provider != "mock":
        raise ValueError("offline command requires fixture mode")
    ordered = research_plan(case.contract).ordered(case.contract)
    snaps = {snap.source: snap for snap in case.snapshots}
    evidence = []
    claims = []
    for task in ordered:
        if task.capability == "fixture_read":
            evidence.extend(collect(snaps.get(task.source)))
        elif task.capability == "synthesize":
            claims = fake_provider(material(case, evidence), case.provider_fault)
        elif task.capability == "verify":
            return verify(case, evidence, claims)
    raise ValueError("research template is missing its verifier")


def markdown(report: dict) -> str:
    def literal(text):
        escaped = html.escape(" ".join(text.split()))
        return re.sub(r"([^\w\s])", r"\\\1", escaped)

    title = {
        "research_radar": "Research Radar",
        "decision_mission": "Technical Decision Mission",
        "repository_steward": "Repository Steward",
    }[report["workflow"]]
    lines = [
        f"# {title} — {report['status']}",
        "",
        f"Source mode: {report['mode']}",
        f"Provider: {report['provider']}",
        "",
        "## Findings",
        "",
    ]
    lines.extend(
        f"- {literal(claim['text'])} [{claim['evidence_id']}]"
        for claim in report["findings"]
    )
    if not report["findings"]:
        lines.append("No verified material findings.")
    if "matrix" in report:
        lines.extend(
            [
                "",
                "## Decision matrix",
                "",
                "| Criterion | Option | Assessment | Evidence |",
                "|---|---|---|---|",
            ]
        )
        lines.extend(
            f"| {c['criterion']} | {c['option']} | {c['assessment']} | {', '.join(c['evidence'])} |"
            for c in report["matrix"]
        )
        lines.extend(["", "Recommendation: " + report["recommendation"]])
    if "repository" in report:
        lines.extend(["", "Repository: " + report["repository"]])
    lines.extend(
        ["", "## Reading notes" if report.get("reading_notes") else "## Sources", ""]
    )
    for card in report.get("reading_notes", []):
        lines.extend(
            [
                "",
                f"### Reading priority {card['reading_priority']} · {literal(card['title'])}",
                f"[Original preprint]({card['source']})",
                "",
            ]
        )
        for field in (
            "authors",
            "date",
            "type",
            "basis",
            "problem_context",
            "reported_contribution",
            "concepts",
            "relevance",
            "why_read",
            "prerequisites",
            "activity",
            "limitations",
        ):
            value = card[field]
            if isinstance(value, list):
                value = ", ".join(value)
            lines.append(
                f"- **{field.replace('_', ' ').capitalize()}** — {literal(value or 'Unavailable')}"
            )
    if report.get("reading_notes"):
        lines.extend(["", "## Evidence records", ""])
    cited = {claim["evidence_id"] for claim in report["findings"]}
    for row in report["evidence"]:
        if "reading_notes" in report and row["id"] not in cited:
            continue
        link = f"- [{row['id']}]({row['uri']})"
        if report["report_detail"] == "standard":
            link += f" · {row['observed_at']} · SHA-256 `{row['content_hash']}`"
        lines.append(link)
    lines.extend(["", "## Coverage and limitations", ""])
    lines.extend(
        f"- Established baseline: {source}" for source in report["baseline_sources"]
    )
    lines.extend(f"- {note}" for note in report["issues"] + report["limitations"])
    return "\n".join(lines) + "\n"
