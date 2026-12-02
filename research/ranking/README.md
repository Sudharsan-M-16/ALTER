# Exploratory research relevance ranking

## Public snapshot experiment v1

From Fedora run `python research/ranking/public_compare.py --out /tmp/alter-public-rank-new.json`. It uses the local `all-minilm:22m` embedding model and the configured local Mistral. The locked input is the earlier pilot's 40 public titles. Five queries cover four projects or learning tracks. Proxy grades were defined before ranking from title evidence; grade 2 or 3 is relevant, and unlisted candidates are implicit zeroes. The production keyword formula is applied to titles only. The running pilot also sees abstracts. Mistral reranks the lexical top 12 and leaves the rest in lexical order. RRF uses k=60.

| Method | Valid / 5 | Precision@5 | Recall@5 in pool | nDCG@5 | MRR |
|---|---:|---:|---:|---:|---:|
| Title-only production keyword score | 5 | .280 | .567 | .495 | .679 |
| BM25 | 5 | .480 | 1.000 | .910 | 1.000 |
| Local embeddings | 5 | .440 | .933 | .844 | 1.000 |
| Mistral rerank | 1 | .400 | .667 | .815 | 1.000 |
| Lexical + embedding RRF | 5 | .480 | 1.000 | .861 | 1.000 |

Mistral scores describe its sole valid run. Counting four failures as zero gives mean nDCG@5 of .163. Keyword ranking hit three of four projects; BM25, embeddings and RRF hit all four. Mistral hit one. BM25 took .29–.42 ms per query. Indexing embeddings took 19.9 s and 655 input tokens for one 40-title batch. With that index in memory, embedding queries took about 12–17 ms, and RRF took 12–18 ms. Embedding requests serve both experimental arms. Mistral took 1.3–6.0 s per query and made five calls. Token counts, server timings, rankings, model digests and failures are in research/experiments/ranking-public-001/results.json.

These are five correlated queries from one window, with proxy grades shaped by visible title terms. Candidate recall is bounded by the captured window. The experiment establishes neither personal preference nor abstract-aware production quality. Keep the live scorer. Repeat on later, independently rated snapshots and add a shared abstract-aware candidate pool when access permits.

## Original synthetic smoke test

This two-query synthetic smoke test measures plumbing and model overhead. It uses proxy relevance grades. The production Radar ranker and the ALTERBench dataset are separate.

- BM25 combines document frequency, saturating term frequency and document length normalization. It is the lexical comparison. [Robertson and Zaragoza](https://doi.org/10.1561/1500000019)
- Sentence embeddings allow a query and candidate to be compared in a vector space. An eligible local embedding model would add a semantic arm. The local installation currently lists only Mistral for generation. [Sentence-BERT](https://aclanthology.org/D19-1410/)
- Reciprocal rank fusion combines rank positions without needing calibrated scores from the component rankers. Add this arm when a local embedding model is available. [Cormack, Clarke and Büttcher](https://doi.org/10.1145/1571941.1572114)
- A bounded reranker can reorder the same candidates and produce a schema-valid but incorrect permutation. The harness checks candidate membership and completeness. [RankGPT](https://aclanthology.org/2023.emnlp-main.923/)

From the repository root in the Fedora project venv, run:

~~~bash
python research/ranking/compare.py --local-rerank --out /tmp/alter-ranking-new.json
~~~

Leave off the local rerank flag for the zero-model lexical experiment. Every method ranks the same pool. The track-keyword arm uses the project's existing term matcher restricted to the nominated track, which differs from the deployed all-track weighted scorer. Ungraded items count as zero for this proxy metric. The labels and indexing choices come from the same synthetic exercise, so the scores are descriptive.

| Query | Track keywords nDCG@5 | BM25 | Local rerank | Rerank wall time |
|---|---:|---:|---:|---:|
| Medical | 0.967 | 0.967 | 1.000 | 6.48 s |
| Delegation | 0.574 | 0.959 | 0.959 | 6.57 s |

Reranking used one existing local Mistral call per query. BM25 took under 1 ms in each run. See the raw report in research/experiments/ranking-synthetic-001. Measure true preferences next. Collect explicit ratings from live digests and a blinded sample of candidates outside the top five. Give all methods the same candidates and use later rated days for evaluation. Report paired nDCG@5, judgment coverage, review time, latency and tokens. Keep the current production policy until there is evidence from that comparison. Add embedding and hybrid arms only when a suitable local model is available without spending.
