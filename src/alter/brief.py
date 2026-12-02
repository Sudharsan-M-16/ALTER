"""Evidence-based reading notes. Suggested study activities are editorial guidance."""

import hashlib
import re

TRACKS = {
    "MedShift": (
        "medical imaging,distribution shift,uncertainty quantification,calibration,selective prediction,abstention,out-of-distribution",
        "Understand conditional probability, calibration error and dataset shift.",
        "Compare coverage and risk across two acquisition sites; distinguish calibration from discrimination.",
    ),
    "ProofLedger": (
        "retrieval-augmented,evidence-grounded,numerical reasoning,financial reasoning,hallucination,factuality,verification",
        "Study retrieval recall, conditional generation and claim-level evidence checking.",
        "Trace a numerical claim to its source and recompute it; record retrieval and reasoning errors separately.",
    ),
    "ALTER": (
        "delegation,autonomous agent,multi-agent,persistent execution,adaptive routing,human-ai,supervision efficiency,agent evaluation,agent reliability",
        "Review decision policies, task dependencies and evaluation under a resource budget.",
        "Specify a matched direct baseline and a failure condition before trying the proposed technique.",
    ),
    "AI research education": (
        "machine learning,deep learning,transformer,foundation model,reasoning,inference-time,reinforcement learning,multimodal,interpretability,alignment,ai safety,evaluation,resource-constrained,efficient inference",
        "Review the paper's objective, training distribution and evaluation metric.",
        "Derive the objective, identify one confound, and propose an ablation with a fixed compute budget.",
    ),
}

STUDY_CUES = {
    "calibration": (
        "Separate calibration error from discrimination and coverage.",
        "Reproduce one reliability plot and compare calibration by acquisition site.",
    ),
    "abstention": (
        "Review selective risk, coverage and conditional error.",
        "Sweep an abstention threshold, report the risk–coverage curve, and check whether it survives a distribution shift.",
    ),
    "distribution shift": (
        "Distinguish covariate shift from a change in the outcome mechanism.",
        "Define one environment as unseen and compare performance and confidence across environments.",
    ),
    "retrieval-augmented": (
        "Review retrieval recall and conditional generation with fixed evidence.",
        "Swap the retrieved evidence while holding the generator fixed to isolate retrieval errors from reasoning errors.",
    ),
    "numerical reasoning": (
        "Review unit consistency, rounding and source attribution.",
        "Recompute one claim from the original source values and trace any error to extraction, arithmetic or presentation.",
    ),
    "verification": (
        "Distinguish provenance checks from evidence that entails a claim.",
        "Compare accepted and rejected claims under the same rubric, including a plausible claim with an invalid citation.",
    ),
    "delegation": (
        "Review opportunity cost and decision rules under a fixed resource budget.",
        "Compare the same case with a deterministic route and one model route. Track verification errors and review time.",
    ),
    "evaluation": (
        "Distinguish the unit of analysis, measurement uncertainty and leakage.",
        "Pick one reported metric and re-score the same cases under a clearly stated alternative rubric.",
    ),
}


def fingerprint(item):
    data = item.excerpt if not item.abstract else item.excerpt + "\n" + item.abstract
    return hashlib.sha256(data.encode()).hexdigest()


def matches(item, *, title_only=False):
    body = (
        item.excerpt if title_only else item.excerpt + " " + item.abstract
    ).casefold()
    return {
        track: [term for term in words.split(",") if term in body]
        for track, (words, _, _) in TRACKS.items()
    }


def prioritize(case, rows, *, titles_allowed=False):
    selected = []
    for snap in case.snapshots:
        for item in snap.items:
            key = f"{snap.source}/{item.id}"
            if (
                key not in rows
                or (not item.abstract and not titles_allowed)
                or case.previous.get(snap.source, {}).get(item.id) == fingerprint(item)
            ):
                continue
            hits = matches(item)
            score = sum(
                len(v) * (1 if k == "AI research education" else 3)
                for k, v in hits.items()
            )
            if score:
                selected.append((-score, key))
    return {key: rows[key] for _, key in sorted(selected)[: case.contract.max_findings]}


def cards(case, accepted):
    items = {f"{s.source}/{i.id}": i for s in case.snapshots for i in s.items}
    result = []
    for priority, key in enumerate(accepted, 1):
        i = items[key]
        hits = {k: v for k, v in matches(i).items() if v}
        track = next(iter(hits))
        title_hits = matches(i, title_only=True)
        title_tracks = [name for name in hits if title_hits[name]]
        abstract_tracks = [name for name in hits if name not in title_tracks]
        concepts = sorted({term for terms in hits.values() for term in terms})
        focus = next(
            (cue for cue in STUDY_CUES if any(cue in term for term in hits[track])),
            None,
        )
        prerequisites, activity = STUDY_CUES[focus] if focus else TRACKS[track][1:]
        sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z])", i.abstract)
        contribution = next(
            (
                s
                for s in sentences
                if re.search(
                    r"\b(we (present|propose|introduce|develop|show|study)|this (paper|work) (presents|introduces|proposes))\b",
                    s,
                    re.IGNORECASE,
                )
            ),
            None,
        )
        result.append(
            {
                "title": i.excerpt,
                "authors": i.authors,
                "date": i.published,
                "source": i.source_uri,
                "type": "arXiv preprint; peer review unverified",
                "basis": "Abstract only; statements are attributed to the authors.",
                "problem_context": sentences[0],
                "reported_contribution": contribution
                or "No explicit contribution sentence extracted; inspect the paper.",
                "concepts": concepts,
                "relevance": list(hits),
                "why_read": " ".join(
                    (
                        [f"Title signals: {', '.join(title_tracks)}."]
                        if title_tracks
                        else []
                    )
                    + (
                        [f"Abstract-only signals: {', '.join(abstract_tracks)}."]
                        if abstract_tracks
                        else []
                    )
                    + [
                        f"Check how the work uses {', '.join(hits[track])}. Topic overlap is a reading lead."
                    ]
                ),
                "prerequisites": prerequisites,
                "activity": activity,
                "limitations": "Methods, empirical claims and generalization have not been independently checked.",
                "reading_priority": priority,
            }
        )
    return result
