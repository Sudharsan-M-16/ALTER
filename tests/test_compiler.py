from alter.templates import Request, compile_request


def test_plain_language_to_inert_radar_contract():
    result = compile_request(
        Request(objective='Monitor research papers containing "reliability".')
    )
    assert result["status"] == "draft"
    c = result["case"]["contract"]
    assert c["mode"] == "research_radar" and c["materiality_keyword"] == "reliability"
    assert c["source_policy"]["allowed_tools"] == ["fixture_read"]
    assert c["limits"]["budget_microusd"] == 0


def test_mixed_intents_and_missing_criteria_are_visible():
    result = compile_request(
        Request(objective="Compare my repository with recent research papers.")
    )
    assert result == {"status": "needs_input", "fields": ["mode"]}
    result = compile_request(Request(objective="Compare storage engines."))
    assert set(result["fields"]) == {"workload", "options", "criteria"}


def test_repo_scope_requires_review_and_unique_target():
    r = compile_request(
        Request(objective="Monitor the public repository octocat/Hello-World.")
    )
    assert r["case"]["contract"]["repository"]["slug"] == "octocat/Hello-World"
    r = compile_request(
        Request(objective="Monitor repository owner/one and owner/two.")
    )
    assert r == {"status": "needs_input", "fields": ["repository"]}
