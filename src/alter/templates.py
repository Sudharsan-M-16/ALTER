import re
from pathlib import Path
from typing import Literal

from pydantic import Field

from .domain import Record, Scenario
from .radar import load_case

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = {
    "research_radar": "radar/material-change",
    "decision_mission": "mission/inventory-choice",
    "repository_steward": "steward/project-updates",
}


class Request(Record):
    mode: Literal["research_radar", "decision_mission", "repository_steward"] | None = (
        None
    )
    objective: str = Field(min_length=1, max_length=4000)
    source_mode: Literal["fixture", "public"] = "fixture"
    provider: Literal["mock", "ollama", "gemini"] = "mock"
    model: str | None = None
    keyword: str | None = None
    repository: str | None = None
    interval_seconds: int = Field(default=86400, ge=60, le=31536000)
    grant_expires_at: int | None = None
    workload: str | None = None
    options: list[str] | None = None
    criteria: list[str] | None = None


def infer_fields(request: Request) -> dict:
    """Infer only recognizable template fields. Authorization always stays in a reviewed draft."""
    text = request.objective
    slug = re.findall(
        r"(?<![\w./-])(?:https://github\.com/)?([A-Za-z0-9_-]+/[A-Za-z0-9_-][A-Za-z0-9_.-]*)(?![\w/-])",
        text,
    )
    slug = list(dict.fromkeys(s.rstrip(".") for s in slug))
    intents = set()
    if re.search(r"\b(compare|comparison|choose between)\b", text, re.IGNORECASE):
        intents.add("decision_mission")
    if re.search(r"\b(repository|pull requests?|github)\b", text, re.IGNORECASE):
        intents.add("repository_steward")
    if re.search(
        r"\b(research|papers|research radar|journal articles)\b", text, re.IGNORECASE
    ):
        intents.add("research_radar")
    mode = request.mode or (intents.pop() if len(intents) == 1 else None)
    fields = {"mode": mode}
    if mode == "repository_steward" and not request.repository and len(slug) == 1:
        fields["repository"] = slug[0]
    if mode == "research_radar" and not request.keyword:
        match = re.search(
            r'\b(?:keyword|phrase|containing)\s+["“]([^"”]{1,160})["”]',
            text,
            re.IGNORECASE,
        )
        if match:
            fields["keyword"] = match[1]
    return fields


def compile_request(request: Request):
    request = request.model_copy(update=infer_fields(request))
    if not request.mode:
        return {"status": "needs_input", "fields": ["mode"]}
    data = load_case(ROOT / "fixtures" / EXAMPLES[request.mode]).model_dump()
    c = data["contract"]
    c.update(
        objective=request.objective,
        provider=request.provider,
        hosted_model=request.model,
        interval_seconds=request.interval_seconds,
    )
    if request.keyword:
        c["materiality_keyword"] = request.keyword
    missing = []
    if request.mode == "research_radar" and not request.keyword:
        missing.append("keyword")
    if request.mode == "decision_mission":
        for name in ("workload", "options", "criteria"):
            value = getattr(request, name)
            if not value:
                missing.append(name)
            else:
                c["mission"][name] = value
    if request.mode == "repository_steward":
        if not request.repository:
            missing.append("repository")
        else:
            c["repository"]["slug"] = request.repository
    if request.source_mode == "public":
        if not request.grant_expires_at:
            missing.append("grant_expires_at")
        mode, tool, sources = {
            "research_radar": ("live_feed", "feed_read", ["arxiv_cs_dc"]),
            "decision_mission": ("live_docs", "docs_read", ["sqlite", "postgresql"]),
            "repository_steward": ("live_repo", "github_read", ["github"]),
        }[request.mode]
        if request.mode == "decision_mission" and request.options:
            from .sources import DOCS

            if any(option not in DOCS for option in request.options):
                return {"status": "needs_input", "fields": ["approved_option_sources"]}
            sources = list(request.options)
        data.update(source_mode=mode, snapshots=[], previous={})
        c["source_policy"].update(
            required_sources=sources,
            allowed_tools=[tool],
            grant_expires_at=request.grant_expires_at,
        )
    if request.provider != "mock" and not request.model:
        missing.append("model")
    if missing:
        return {"status": "needs_input", "fields": missing}
    return {"status": "draft", "case": Scenario.model_validate(data).model_dump()}
