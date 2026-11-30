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


def fingerprint(item):
    data = item.excerpt if not item.abstract else item.excerpt + "\n" + item.abstract
    return hashlib.sha256(data.encode()).hexdigest()


def matches(item):
    body = (item.excerpt + " " + item.abstract).casefold()
    return {
        track: [term for term in words.split(",") if term in body]
        for track, (words, _, _) in TRACKS.items()
    }


def prioritize(case, rows):
    selected = []
    for snap in case.snapshots:
        for item in snap.items:
            key = f"{snap.source}/{item.id}"
            if (
                key not in rows
                or not item.abstract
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
                "concepts": sorted({t for terms in hits.values() for t in terms}),
                "relevance": list(hits),
                "why_read": "Connects " + ", ".join(hits[track]) + " to " + track + ".",
                "prerequisites": TRACKS[track][1],
                "activity": TRACKS[track][2],
                "limitations": "Methods, empirical claims and generalization have not been independently checked.",
                "reading_priority": priority,
            }
        )
    return result
