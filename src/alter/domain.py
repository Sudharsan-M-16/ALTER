"""Contracts and plan validation shared by every entry point."""

from collections import deque
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class Record(BaseModel):
    model_config = ConfigDict(
        extra="forbid", strict=True, frozen=True, str_strip_whitespace=True
    )


Key = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_-]{0,63}$")]
Text = Annotated[str, Field(min_length=1, max_length=4096)]
Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
ARXIV_TITLE_FEED = "arxiv_ai_titles"
ARXIV_TITLE_MAX_ENTRIES = 2000


class Limits(Record):
    max_tasks: int = Field(ge=1, le=8)
    max_parallel: int = Field(ge=1, le=3)
    max_model_calls: int = Field(ge=0, le=5)
    max_retries_per_task: int = Field(ge=0, le=1)
    deadline_seconds: int = Field(ge=1, le=300)
    budget_microusd: int = Field(ge=0, le=200000)


class SourcePolicy(Record):
    grant_expires_at: int | None = Field(default=None, gt=0)
    required_sources: list[Key] = Field(min_length=1, max_length=6)
    allowed_tools: list[
        Literal["fixture_read", "feed_read", "github_read", "docs_read"]
    ] = Field(min_length=1, max_length=1)

    @field_validator("required_sources")
    @classmethod
    def unique_sources(cls, value: list[str]) -> list[str]:
        if len(set(value)) != len(value):
            raise ValueError("duplicate source")
        return value


class Mission(Record):
    workload: Text
    options: list[Key] = Field(min_length=2, max_length=4)
    criteria: list[Key] = Field(min_length=1, max_length=4)

    @model_validator(mode="after")
    def unique(self) -> Self:
        if len(set(self.options)) != len(self.options) or len(
            set(self.criteria)
        ) != len(self.criteria):
            raise ValueError("duplicate option or criterion")
        return self


class Repository(Record):
    slug: Annotated[
        str, Field(pattern=r"^[A-Za-z0-9_-]{1,39}/[A-Za-z0-9_-][A-Za-z0-9_.-]{0,99}$")
    ]
    window: int = Field(ge=1, le=50)


class ResponsibilityContract(Record):
    schema_version: Literal[1]
    mode: Literal["research_radar", "decision_mission", "repository_steward"]
    mission: Mission | None = None
    repository: Repository | None = None
    objective: Text
    materiality_keyword: Text
    research_brief: bool = False
    max_findings: int = Field(default=5, ge=1, le=20)
    interval_seconds: int = Field(ge=60, le=31536000)
    source_policy: SourcePolicy
    output: Literal["evidence_digest", "comparison_matrix", "repository_summary"]
    verification: Literal["exact_excerpt_and_coverage"]
    activation: Literal["explicit"]
    report_detail: Literal["standard", "compact"] = "standard"
    baseline_behavior: Literal["record_only", "summarize_current"] = "record_only"
    external_mutation: Literal["forbidden"]
    limits: Limits
    hosted_model: (
        Annotated[str, Field(pattern=r"^[a-zA-Z0-9][a-zA-Z0-9._:-]{0,99}$")] | None
    ) = None
    provider: Literal["mock", "ollama", "gemini"] = "mock"

    @model_validator(mode="after")
    def bound_provider(self) -> Self:
        outputs = {
            "research_radar": "evidence_digest",
            "decision_mission": "comparison_matrix",
            "repository_steward": "repository_summary",
        }
        if (
            (self.mode == "decision_mission") != (self.mission is not None)
            or (self.mode == "repository_steward") != (self.repository is not None)
            or self.output != outputs[self.mode]
        ):
            raise ValueError("workflow inputs and requested deliverable must match")
        if (self.provider == "mock") != (self.hosted_model is None):
            raise ValueError("model identifier and selected provider must agree")
        return self


class TaskSpec(Record):
    id: Key
    capability: Literal[
        "fixture_read", "feed_read", "github_read", "docs_read", "synthesize", "verify"
    ]
    source: Key | None = None
    depends_on: list[Key] = Field(default_factory=list, max_length=8)


class Plan(Record):
    tasks: list[TaskSpec] = Field(min_length=1, max_length=8)

    def ordered(self, contract: ResponsibilityContract) -> list[TaskSpec]:
        if len(self.tasks) > contract.limits.max_tasks:
            raise ValueError("task limit exceeded")
        by_id = {node.id: node for node in self.tasks}
        if len(by_id) != len(self.tasks):
            raise ValueError("duplicate task ID")
        dependents: dict[str, list[str]] = {key: [] for key in by_id}
        remaining = {}
        for node in self.tasks:
            if node.capability.endswith("_read") and (
                node.source not in contract.source_policy.required_sources
                or node.capability not in contract.source_policy.allowed_tools
            ):
                raise ValueError("source or tool outside contract")
            if len(set(node.depends_on)) != len(node.depends_on):
                raise ValueError("duplicate dependency")
            remaining[node.id] = len(node.depends_on)
            for parent in node.depends_on:
                if parent not in by_id:
                    raise ValueError("dangling dependency")
                dependents[parent].append(node.id)
        ready = deque(key for key, count in remaining.items() if count == 0)
        ordered = []
        while ready:
            key = ready.popleft()
            ordered.append(by_id[key])
            for child in dependents[key]:
                remaining[child] -= 1
                if remaining[child] == 0:
                    ready.append(child)
        if len(ordered) != len(by_id):
            raise ValueError("dependency cycle")
        if (
            sum(node.capability == "synthesize" for node in ordered)
            > contract.limits.max_model_calls
        ):
            raise ValueError("model call limit exceeded")
        return ordered


def research_plan(contract: ResponsibilityContract) -> Plan:
    reads = [
        TaskSpec(
            id=f"read_{i}",
            capability=contract.source_policy.allowed_tools[0],
            source=source,
        )
        for i, source in enumerate(contract.source_policy.required_sources)
    ]
    draft = TaskSpec(
        id="draft", capability="synthesize", depends_on=[task.id for task in reads]
    )
    return Plan(
        tasks=[
            *reads,
            draft,
            TaskSpec(id="verify", capability="verify", depends_on=["draft"]),
        ]
    )


class Item(Record):
    abstract: str = Field(default="", max_length=12000)
    authors: list[str] = Field(default_factory=list, max_length=300)
    published: str | None = None
    id: Key
    excerpt: Text
    source_uri: Text | None = None
    option: Key | None = None
    criterion: Key | None = None
    assessment: Literal["meets", "fails", "uncertain"] | None = None


class SourceSnapshot(Record):
    source: Key
    observed_at: Annotated[str, Field(pattern=r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")]
    status: Literal["ok", "unavailable"]
    items: list[Item] = Field(max_length=ARXIV_TITLE_MAX_ENTRIES)
    failure_reason: Key | None = None
    retry_after_seconds: int | None = Field(default=None, ge=0, le=2147483647)

    @model_validator(mode="after")
    def consistent(self) -> Self:
        if self.source != ARXIV_TITLE_FEED and len(self.items) > 500:
            raise ValueError("source snapshot exceeds entry limit")
        if self.status == "unavailable" and self.items:
            raise ValueError("unavailable source contains observations")
        if len({item.id for item in self.items}) != len(self.items):
            raise ValueError("duplicate item ID")
        return self


class Scenario(Record):
    id: Key
    source_mode: Literal["fixture", "live_feed", "live_repo", "live_docs"] = "fixture"
    contract: ResponsibilityContract
    snapshots: list[SourceSnapshot] = Field(max_length=6)
    previous: dict[Key, dict[Key, Digest]]
    provider_fault: Literal["none", "unknown_id", "unsupported", "omit"] = "none"

    @model_validator(mode="after")
    def scoped(self) -> Self:
        if ARXIV_TITLE_FEED in self.contract.source_policy.required_sources and (
            self.source_mode != "live_feed"
            or self.contract.source_policy.required_sources != [ARXIV_TITLE_FEED]
            or self.contract.provider != "mock"
            or self.contract.max_findings > 5
        ):
            raise ValueError(
                "arXiv title discovery requires an isolated, deterministic feed grant capped at five findings"
            )
        if self.contract.research_brief and (
            self.source_mode != "live_feed"
            or self.contract.source_policy.required_sources != ["arxiv_ai_pilot"]
        ):
            raise ValueError(
                "research brief requires the approved abstract-bearing arXiv feed"
            )
        tool = self.contract.source_policy.allowed_tools[0]
        if self.source_mode == "fixture" and tool != "fixture_read":
            raise ValueError("fixture mode requires fixture_read")
        if (
            self.source_mode in {"fixture", "live_repo"}
            and self.contract.provider == "gemini"
        ):
            raise ValueError(
                "cloud inference requires approved public research source types"
            )
        if self.source_mode == "fixture" and any(
            item.source_uri is not None
            for snap in self.snapshots
            for item in snap.items
        ):
            raise ValueError("fixture links are derived from fixture IDs")
        live_tools = {
            "live_feed": ("research_radar", "feed_read"),
            "live_repo": ("repository_steward", "github_read"),
            "live_docs": ("decision_mission", "docs_read"),
        }
        if self.source_mode != "fixture" and (
            live_tools[self.source_mode] != (self.contract.mode, tool)
            or self.snapshots
            or self.previous
            or self.provider_fault != "none"
        ):
            raise ValueError(
                "live runs require gateway observations and stored checkpoints"
            )
        if (
            self.source_mode != "fixture"
            and self.contract.source_policy.grant_expires_at is None
        ):
            raise ValueError("live source grant requires an expiry")
        sources = {obs.source for obs in self.snapshots}
        if len(sources) != len(self.snapshots):
            raise ValueError("duplicate snapshot")
        if (sources | self.previous.keys()) - set(
            self.contract.source_policy.required_sources
        ):
            raise ValueError("unapproved fixture source")
        return self


class Evidence(Record):
    id: str
    source: Key
    item: Key
    uri: str
    observed_at: str
    content_hash: Digest
    excerpt: Text


class Claim(Record):
    evidence_id: str
    text: Text
