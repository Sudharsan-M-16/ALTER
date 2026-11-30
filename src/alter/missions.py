"""Transparent comparison using source-grounded, explicit criterion labels."""


def comparison(case, report):
    mission = case.contract.mission
    supported = {claim["evidence_id"] for claim in report["findings"]}
    matrix = []
    scores = dict.fromkeys(mission.options, 0)
    missing = False
    for criterion in mission.criteria:
        for option in mission.options:
            labels = {}
            for snap in case.snapshots:
                for item in snap.items:
                    evidence_id = f"{snap.source}/{item.id}"
                    if (item.criterion, item.option) == (
                        criterion,
                        option,
                    ) and evidence_id in supported:
                        labels[evidence_id] = item.assessment
            values = set(labels.values())
            outcome = (
                next(iter(values))
                if len(values) == 1
                else ("conflict" if values else "unknown")
            )
            if outcome not in {"meets", "fails"}:
                missing = True
            scores[option] += int(outcome == "meets")
            matrix.append(
                {
                    "criterion": criterion,
                    "option": option,
                    "assessment": outcome or "unknown",
                    "evidence": sorted(labels),
                }
            )
    winners = [
        option for option, total in scores.items() if total == max(scores.values())
    ]
    report["matrix"] = matrix
    report["workload"] = mission.workload
    report["limitations"] = [
        "Assessments use the declared rubric. Criteria have equal weight.",
        "Performance claims require a workload experiment.",
    ]
    if missing or report["issues"]:
        report["status"] = "DECISION_REQUIRED" if supported else "UNKNOWN"
        report["recommendation"] = (
            "Review the missing or conflicting evidence before choosing."
        )
    elif len(winners) != 1:
        report["status"] = "DECISION_REQUIRED"
        report["recommendation"] = (
            "The criteria produce a tie. Specify which criterion takes priority."
        )
    else:
        report["status"] = "VERIFIED"
        report["recommendation"] = (
            f"Under the declared criteria, {winners[0]} meets the most requirements."
        )
