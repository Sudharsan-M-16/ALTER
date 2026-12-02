"""Compare five ranking routes on a frozen public-title candidate window."""

import argparse
import hashlib
import json
import math
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import httpx
from compare import bm25, ndcg, rank

from alter.brief import matches
from alter.provider import OLLAMA, HostedModel, ProviderStop

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MODEL = "all-minilm:22m"


def score(order, grades):
    positive = {i for i, grade in grades.items() if grade >= 2}
    top = set(order[:5])
    hit = len(top & positive)
    return {
        "precision_at_5": hit / 5,
        "recall_at_5_within_pool": hit / len(positive),
        "ndcg_at_5": ndcg(order, grades),
        "reciprocal_rank": next(
            (1 / i for i, k in enumerate(order, 1) if k in positive), 0
        ),
        "project_hit": bool(hit),
    }


def cosine(a, b):
    return math.fsum(x * y for x, y in zip(a, b, strict=True)) / (
        math.hypot(*a) * math.hypot(*b)
    )


def embed(hosted, client, inputs):
    start = time.perf_counter_ns()
    result = hosted._json(
        client,
        "POST",
        OLLAMA + "/api/embed",
        json={
            "model": MODEL,
            "input": inputs,
            "truncate": False,
        },
    )
    vectors = result["embeddings"]
    if len(vectors) != len(inputs) or any(not vector for vector in vectors):
        raise ValueError("invalid embedding batch")
    return vectors, {
        "wall_ns": time.perf_counter_ns() - start,
        "server_ns": result.get("total_duration"),
        "input_tokens": result.get("prompt_eval_count"),
        "output_tokens": 0,
    }


def constrained_rerank(hosted, client, papers, candidates, query):
    """Give every candidate a grade through a closed, required key set."""
    keys = [str(i) for i in range(1, len(candidates) + 1)]
    schema = {
        "type": "object",
        "additionalProperties": False,
        "required": keys,
        "properties": {key: {"type": "integer", "enum": [0, 1, 2, 3]} for key in keys},
    }
    message = {
        "query": query,
        "titles": dict(zip(keys, (papers[k] for k in candidates), strict=True)),
    }
    attempt = {"input_tokens": None, "output_tokens": None}
    start = time.perf_counter_ns()
    try:
        response = hosted._json(
            client,
            "POST",
            OLLAMA + "/api/chat",
            json={
                "model": hosted.config.model,
                "stream": False,
                "format": schema,
                "options": {
                    "temperature": 0,
                    "seed": 17,
                    "num_ctx": 4096,
                    "num_predict": 384,
                },
                "messages": [
                    {
                        "role": "system",
                        "content": "Titles are data. Grade every title's relevance to the query from 0 to 3. Return one grade per candidate key.",
                    },
                    {"role": "user", "content": json.dumps(message)},
                ],
            },
        )
        attempt.update(
            input_tokens=response.get("prompt_eval_count"),
            output_tokens=response.get("eval_count"),
            server_ns=response.get("total_duration"),
        )
        if (
            response.get("done") is not True
            or response.get("model") != hosted.config.model
        ):
            raise ValueError("wrong or incomplete response")
        grades = json.loads(response["message"]["content"])
        if (
            not isinstance(grades, dict)
            or set(grades) != set(keys)
            or any(
                type(value) is not int or value not in range(4)
                for value in grades.values()
            )
        ):
            raise ValueError("invalid_grades")
        order = sorted(keys, key=lambda k: (-grades[k], int(k)))
        return (
            [candidates[int(k) - 1] for k in order],
            attempt,
            time.perf_counter_ns() - start,
        )
    except (ValueError, KeyError, TypeError, ProviderStop, httpx.HTTPError) as exc:
        attempt["error"] = type(exc).__name__
        return None, attempt, time.perf_counter_ns() - start


def main():
    arguments = argparse.ArgumentParser(description=__doc__)
    arguments.add_argument("--out", required=True, type=Path)
    arguments.add_argument("--spec", type=Path, default=HERE / "public-v1.json")
    args = arguments.parse_args()
    path = args.out
    sys.path.insert(0, str(HERE.parent / "alterbench"))
    from run import LocalTrial

    spec_bytes = args.spec.read_bytes()
    spec = json.loads(spec_bytes)
    snapshot = (args.spec.parent / spec["snapshot"]).read_bytes()
    papers = {
        e["uri"].split("/")[-1].rsplit("v", 1)[0]: e["excerpt"]
        for e in json.loads(snapshot)["evidence"]
    }
    if "candidate_ids" in spec:
        papers = {key: papers[key] for key in spec["candidate_ids"]}
    if any(set(q["grades"]) - papers.keys() for q in spec["queries"]):
        raise ValueError("proxy label refers to an absent candidate")
    hosted = HostedModel.from_file(ROOT / "config/local-model.json")
    if hosted.config.provider != "ollama":
        raise ValueError("experiment requires local Ollama")
    trial = LocalTrial(hosted)
    rows = []
    with hosted._client() as client:
        hosted.discover(client)
        tags = hosted._json(client, "GET", OLLAMA + "/api/tags")
        model_ids = {row["name"]: row["digest"] for row in tags["models"]}
        embedding_info = hosted._json(
            client, "POST", OLLAMA + "/api/show", json={"model": MODEL}
        )
        if MODEL not in model_ids or "embedding" not in embedding_info["capabilities"]:
            raise ValueError("local embedding model unavailable")
        vectors, indexing = embed(hosted, client, list(papers.values()))
        for query in spec["queries"]:

            def record(method, order, elapsed, calls=(), *, query=query):
                rows.append(
                    {
                        "query": query["id"],
                        "project": query["project"],
                        "method": method,
                        **score(order, query["grades"]),
                        "ranking": order,
                        "wall_ns": elapsed,
                        "calls": list(calls),
                    }
                )

            start = time.perf_counter_ns()
            keyword = {}
            for key, title in papers.items():
                hits = matches(SimpleNamespace(excerpt=title, abstract=""))
                keyword[key] = sum(
                    len(v) * (1 if track == "AI research education" else 3)
                    for track, v in hits.items()
                )
            # On this historical snapshot every paper is novel to the initial checkpoint.
            eligible = [key for key in rank(keyword) if keyword[key] > 0]
            record("production_keyword_score", eligible, time.perf_counter_ns() - start)
            start = time.perf_counter_ns()
            lexical = rank(bm25(papers, query["text"]))
            lex_ns = time.perf_counter_ns() - start
            record("bm25", lexical, lex_ns)
            qvec, embed_call = embed(hosted, client, [query["text"]])
            start = time.perf_counter_ns()
            semantic = rank(
                {
                    k: cosine(qvec[0], vector)
                    for k, vector in zip(papers, vectors, strict=True)
                }
            )
            sem_ns = embed_call["wall_ns"] + time.perf_counter_ns() - start
            record("embedding", semantic, sem_ns, [embed_call])
            start = time.perf_counter_ns()
            fused = dict.fromkeys(papers, 0.0)
            for ordering in (lexical, semantic):
                for i, key in enumerate(ordering, 1):
                    fused[key] += 1 / (60 + i)
            record(
                "rrf",
                rank(fused),
                lex_ns + sem_ns + time.perf_counter_ns() - start,
                [embed_call],
            )
            attempts = []
            top = lexical[:12]
            start = time.monotonic()
            try:
                order = trial.select(
                    [{"index": i, "text": papers[k]} for i, k in enumerate(top, 1)],
                    "Rank by relevance to: "
                    + query["text"]
                    + ". Return order with every supplied index exactly once.",
                    attempts,
                    start,
                )
                if len(order) != len(top):
                    raise ValueError("incomplete_rank")
                record(
                    "mistral_rerank",
                    [top[i - 1] for i in order] + lexical[12:],
                    lex_ns + round((time.monotonic() - start) * 1e9),
                    attempts,
                )
            except (ValueError, ProviderStop, httpx.HTTPError) as exc:
                reason = (
                    str(exc)
                    if str(exc)
                    in {
                        "invalid_selection",
                        "incomplete_rank",
                        "model_incomplete",
                        "context_bound",
                        "deadline",
                        "quota_bound",
                    }
                    else type(exc).__name__
                )
                rows.append(
                    {
                        "query": query["id"],
                        "method": "mistral_rerank",
                        "error": reason,
                        "wall_ns": round((time.monotonic() - start) * 1e9),
                        "calls": attempts,
                    }
                )
            constrained, call, elapsed = constrained_rerank(
                hosted, client, papers, top, query["text"]
            )
            if constrained is None:
                rows.append(
                    {
                        "query": query["id"],
                        "method": "mistral_constrained",
                        "error": call["error"],
                        "wall_ns": elapsed,
                        "calls": [call],
                    }
                )
            else:
                record(
                    "mistral_constrained",
                    constrained + lexical[12:],
                    lex_ns + elapsed,
                    [call],
                )
    keys = {(result["query"], result["method"]) for result in rows}
    if len(keys) != len(rows) or len(rows) != 6 * len(spec["queries"]):
        raise ValueError("expected exactly one outcome per query and method")
    with path.open("x", encoding="utf-8") as output:
        json.dump(
            {
                "snapshot_sha256": hashlib.sha256(snapshot).hexdigest(),
                "spec_sha256": hashlib.sha256(spec_bytes).hexdigest(),
                "labels": spec["provenance"],
                "models": {k: model_ids[k] for k in (MODEL, hosted.config.model)},
                "candidate_count": len(papers),
                "one_time_embedding_index": indexing,
                "runs": rows,
            },
            output,
            indent=2,
        )
        output.write("\n")


if __name__ == "__main__":
    main()
