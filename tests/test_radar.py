import json
import subprocess
import sys
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st
from pydantic import ValidationError

from alter.domain import Plan, ResponsibilityContract, Scenario, TaskSpec, research_plan
from alter.radar import load_case, run

ROOT = Path(__file__).resolve().parents[1] / "fixtures" / "radar"
ORACLE = json.loads((ROOT / "oracle.json").read_text())


@pytest.mark.parametrize("expected", ORACLE, ids=[row["id"] for row in ORACLE])
def test_rubric(expected):
    case = load_case(ROOT / expected["id"])
    result = run(case)
    assert result["status"] == expected["status"]
    assert [claim["evidence_id"] for claim in result["findings"]] == expected[
        "findings"
    ]
    assert result["mode"] == "fixture"
    assert result["cost_microusd"] == 0
    assert run(case) == result


@pytest.fixture
def case():
    return load_case(ROOT / "material-change")


def test_duplicate_content(case):
    report = run(case)
    data = case.model_dump()
    data["previous"]["systems"]["paper"] = report["evidence"][0]["content_hash"]
    assert run(Scenario.model_validate(data))["status"] == "NO_CHANGE"


@pytest.mark.parametrize(
    "fault", ["missing", "typo", "excess", "forbidden", "negative", "coerced"]
)
def test_contract_validation(case, fault):
    data = case.contract.model_dump()
    if fault == "missing":
        del data["objective"]
    elif fault == "typo":
        data["source_polcy"] = {}
    elif fault == "forbidden":
        data["source_policy"]["allowed_tools"] = ["shell"]
    else:
        data["limits"]["max_parallel"] = {"excess": 4, "negative": -1, "coerced": "2"}[
            fault
        ]
    with pytest.raises(ValidationError):
        ResponsibilityContract.model_validate(data)


@pytest.mark.parametrize(
    "fault,reason",
    [
        ("cycle", "cycle"),
        ("dangling", "dangling"),
        ("duplicate", "duplicate task"),
        ("source", "outside contract"),
    ],
)
def test_bad_plan(case, fault, reason):
    data = research_plan(case.contract).model_dump()
    first = data["tasks"][0]
    if fault in ("cycle", "dangling"):
        first["depends_on"] = ["verify" if fault == "cycle" else "missing"]
    elif fault == "duplicate":
        first["id"] = "draft"
    else:
        first["source"] = "unapproved"
    with pytest.raises(ValueError, match=reason):
        Plan.model_validate(data).ordered(case.contract)


def test_unknown_capability():
    with pytest.raises(ValidationError):
        TaskSpec(id="bad", capability="unknown")


@pytest.mark.parametrize("field,value", [("max_tasks", 1), ("max_model_calls", 0)])
def test_reject_before_execution(case, field, value, monkeypatch):
    data = case.model_dump()
    data["contract"]["limits"][field] = value

    def surprise(*args):
        pytest.fail("tool called before validation")

    monkeypatch.setattr("alter.radar.collect", surprise)
    monkeypatch.setattr("alter.radar.fake_provider", surprise)
    with pytest.raises(ValueError, match="limit"):
        run(Scenario.model_validate(data))


@given(st.permutations([0, 1, 2, 3]))
def test_sort_is_dependency_safe(permutation):
    case = load_case(ROOT / "material-change")
    tasks = research_plan(case.contract).tasks
    ordered = Plan(tasks=[tasks[i] for i in permutation]).ordered(case.contract)
    seen = set()
    for task in ordered:
        assert set(task.depends_on) <= seen
        seen.add(task.id)


def test_cli(tmp_path):
    def execute(dest):
        command = [
            sys.executable,
            "-m",
            "alter",
            "run",
            "--case",
            str(ROOT / "material-change"),
            "--out",
            str(dest),
        ]
        return subprocess.run(command, capture_output=True, text=True, check=True)

    for name in ("a", "b"):
        assert execute(tmp_path / name).stdout.strip() == "VERIFIED"
    for name in ("report.json", "report.md"):
        assert (tmp_path / "a" / name).read_bytes() == (
            tmp_path / "b" / name
        ).read_bytes()
    assert "fixture://systems/paper" in (tmp_path / "a/report.md").read_text()
