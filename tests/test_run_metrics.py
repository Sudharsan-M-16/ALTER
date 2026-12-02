from alter.store import run_metrics


def test_run_metrics_distinguishes_observed_usage_and_incomplete_latency():
    data = {
        "attempts": [
            {"started": 1, "ended": 3, "attempt": 1, "state": "TRANSIENT"},
            {"started": 4, "ended": None, "attempt": 2, "state": "RUNNING"},
        ],
        "model_attempts": [
            {"input_tokens": None, "output_tokens": None},
            {"input_tokens": 20, "output_tokens": 4},
        ],
        "state": "OPEN",
        "report": None,
    }
    metrics = run_metrics(
        data, [("review_required", 3, "OPEN"), ("review_required", 1, "REVIEWED")]
    )
    assert metrics["attempt_span_seconds"] is None
    assert metrics["retries"] == 1 and metrics["unsuccessful_attempts"] == 1
    assert (
        metrics["model_reservations"] == 2
        and metrics["model_reservations_with_usage"] == 1
    )
    assert metrics["known_input_tokens"] == 20
    assert metrics["grouped_duplicate_notifications"] == 2
    assert metrics["verification_state"] is None
    assert metrics["current_review_decisions"] == 1
    data["attempts"].pop()
    assert run_metrics(data, [])["attempt_span_seconds"] is None
