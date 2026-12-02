"""Compare local rankers on a separate synthetic relevance dataset."""

import argparse
import json
import math
import re
import sys
import time
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import httpx

from alter.brief import matches
from alter.provider import ProviderStop

HERE = Path(__file__).resolve().parent


def tokens(text):
    return re.findall(r"\w+", text.casefold())


def bm25(papers, query):
    counts = {key: Counter(tokens(text)) for key, text in papers.items()}
    avg_length = sum(count.total() for count in counts.values()) / len(counts)
    scores = dict.fromkeys(papers, 0.0)
    for term in sorted(set(tokens(query))):
        df = sum(term in count for count in counts.values())
        idf = math.log1p((len(counts) - df + 0.5) / (df + 0.5))
        for key, count in counts.items():
            tf = count[term]
            length = 1.2 * (0.25 + 0.75 * count.total() / avg_length)
            scores[key] += idf * tf * 2.2 / (tf + length)
    return scores


def rank(scores):
    return sorted(scores, key=lambda key: (-scores[key], key))


def ndcg(order, grades):
    def dcg(values):
        return sum(
            (2**grade - 1) / math.log2(i + 2) for i, grade in enumerate(values[:5])
        )

    return dcg([grades.get(k, 0) for k in order]) / dcg(
        sorted(grades.values(), reverse=True)
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--local-rerank", action="store_true")
    args = parser.parse_args()
    data = json.loads((HERE / "fixtures.json").read_text())
    papers = data["papers"]
    rows = []
    trial = None
    model = None
    if args.local_rerank:
        sys.path.insert(0, str(HERE.parent / "alterbench"))
        from run import ROOT, LocalTrial

        from alter.provider import OLLAMA, HostedModel

        hosted = HostedModel.from_file(ROOT / "config/local-model.json")
        if hosted.config.provider != "ollama":
            raise ValueError("reranking requires local Ollama")
        with hosted._client() as client:
            hosted.discover(client)
            tags = hosted._json(client, "GET", OLLAMA + "/api/tags")
        model = next(
            {"name": m["name"], "digest": m["digest"]}
            for m in tags["models"]
            if m["name"] == hosted.config.model
        )
        trial = LocalTrial(hosted)
    for query in data["queries"]:
        start = time.perf_counter_ns()
        keywords = rank(
            {
                k: len(matches(SimpleNamespace(excerpt=t, abstract=""))[query["track"]])
                for k, t in papers.items()
            }
        )
        keyword_ns = time.perf_counter_ns() - start
        start = time.perf_counter_ns()
        lexical = rank(bm25(papers, query["text"]))
        lexical_ns = time.perf_counter_ns() - start
        outcomes = [
            ("track_keywords", keywords, keyword_ns, []),
            ("bm25", lexical, lexical_ns, []),
        ]
        if trial:
            start, attempts = time.monotonic(), []
            candidates = [
                {"index": i, "text": papers[k]} for i, k in enumerate(lexical, 1)
            ]
            instruction = (
                "Rank all supplied records for relevance to "
                + query["text"]
                + ". Return JSON with order containing every supplied index exactly once."
            )
            try:
                order = trial.select(candidates, instruction, attempts, start)
                if len(order) != len(candidates):
                    raise ValueError("incomplete_ranking")
                outcomes.append(
                    (
                        "local_rerank",
                        [lexical[i - 1] for i in order],
                        lexical_ns + round((time.monotonic() - start) * 1e9),
                        attempts,
                    )
                )
            except (ValueError, ProviderStop, httpx.HTTPError) as exc:
                rows.append(
                    {
                        "query": query["id"],
                        "method": "local_rerank",
                        "error": type(exc).__name__,
                        "attempts": attempts,
                    }
                )
        for method, order, wall_ns, attempts in outcomes:
            rows.append(
                {
                    "query": query["id"],
                    "method": method,
                    "ranking": order,
                    "ndcg_at_5": ndcg(order, query["grades"]),
                    "wall_ns": wall_ns,
                    "attempts": attempts,
                }
            )
    with args.out.open("x", encoding="utf-8") as out:
        json.dump(
            {"grades": data["provenance"], "model": model, "runs": rows}, out, indent=2
        )
        out.write("\n")


if __name__ == "__main__":
    main()
