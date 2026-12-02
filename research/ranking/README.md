# Exploratory research relevance ranking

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
