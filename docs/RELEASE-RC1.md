# ALTER v0.1.0-rc.1 engineering release

The engineering release covers the three approved workflows and eight capabilities mapped in [verification](VERIFICATION.md). This prerelease bundles the tested implementation, public-source demonstrations, synthetic cases and reproducible local experiments. The Python package version is `0.1.0rc1`. See [operator handoff](OPERATOR-HANDOFF.md) for local setup and the genuine human evaluation procedure.

## Source recovery

PR #2 added a separately approved daily title-only responsibility using the official arXiv RSS endpoint for cs.AI, cs.LG, cs.CL, cs.CV and cs.MA. It has its own grant and checkpoint, a five-finding cap, zero monetary budget and deterministic selection. The existing abstract-based Atom responsibility and checkpoint stay active. Both data routes preserve provenance. Only a successful scoped read can establish a baseline or return NO_CHANGE. The RSS parser does not turn description fields into abstracts. The official service applies aggregate spacing and single-connection requirements. Workers in a single ALTER database coordinate via a persisted shared slot. Manual tools and separate deployments must coordinate externally. [arXiv RSS documentation](https://info.arxiv.org/help/rss.html) · [API terms](https://info.arxiv.org/help/api/tou.html)

The approved Atom endpoint previously returned HTTP 403. The approved live RSS check timed out, a request inside cooldown was blocked locally, and a permitted read after cooldown timed out again. All reported UNKNOWN. The existing Atom checkpoint digest matched before and after deployment. A fixture verified a successful RSS baseline, a quiet recheck, the finding cap and failure behavior. End-to-end public RSS recovery is still unverified on this machine. Preserve the authority boundary while investigating persistent network or publisher-side causes.

## Ranking comparison

All methods use the same title pool per query. The original results and all prior negative runs are retained. The new paired run compares the captured 40-title window with a curated public archive pool of 12 papers from 2017–2023. The archive is a contrast set rather than an independent time-sampled feed. Five and four queries respectively use separate AI-authored proxy labels.

| Method | Captured valid / 5 | Mean nDCG@5 | Archive valid / 4 | Mean nDCG@5 |
|---|---:|---:|---:|---:|
| Keyword formula, title input | 5 | .495 | 4 | .359 |
| BM25 | 5 | .910 | 4 | .844 |
| Local all-MiniLM | 5 | .844 | 4 | .904 |
| BM25 + embeddings RRF | 5 | .861 | 4 | .888 |
| Mistral permutation | 2 | .219 | 2 | .472 |
| Mistral closed grade map | 5 | .864 | 4 | .926 |

Invalid rankings score zero in the displayed means. The failed permutations contained indices outside the candidate set or repeated indices, which the verifier reports as invalid_selection. The new JSON schema requests one integer grade per fixed candidate key. The runner validates coverage and converts grades to a deterministic ranking with lexical tie-breaking. Validity improved from 4/9 to 9/9 with this model and settings. The schema and requested task both changed, so this is an intervention comparison rather than a grammar-only attribution. The raw JSON reports include precision, within-pool recall, nDCG, reciprocal rank, project hits, model IDs, latency, tokens and failures. Embedding and RRF share the same embedding calls. On the captured window median BM25 was 0.39 ms; embeddings excluding indexing took 17.6 ms; constrained reranking took 14.7 s. Model concurrency and warm-up can affect timing. Genuine relevance judgments and abstract-aware comparisons are still needed. Production ranking was preserved.

~~~bash
python research/ranking/public_compare.py --out /tmp/alter-captured-new.json
python research/ranking/public_compare.py --spec research/ranking/archive-v1.json --out /tmp/alter-archive-new.json
~~~

The commands use the existing local Mistral profile and local `all-minilm:22m`. See original results under research/experiments/ranking-public-001 and paired results under ranking-constrained-001 and ranking-archive-001.

## Minimum sufficient intelligence

Six separately versioned synthetic cases cover exact filtering, comparison, semantic authority, multi-source synthesis, two-step reasoning and conflicting evidence. All routes share the evidence pool and callable routes share the same local model, schema and per-call settings. The fixed-branch route gives two partial proposals to a final full-context call. Those calls run sequentially in the experiment. Adaptive execution uses typed operations for exact cases and a direct model for prose. Verified quality requires both the correct choice and the exact predeclared citation set.

| Route | Correct choice / 6 | Verified / 6 | Escalations | Calls | Input / output tokens | Median decision time |
|---|---:|---:|---:|---:|---:|---:|
| Deterministic | 3 | 2 | 4 | 0 | 0 / 0 | under 1 ms |
| Direct | 4 | 0 | 0 | 6 | 1167 / 109 | 2.37 s |
| Adaptive | 5 | 2 | 0 | 4 | 815 / 74 | 2.01 s |
| Fixed branches | 4 | 1 | 1 | 18 | 3217 / 329 | 6.32 s |

The deterministic route answered exact cases and abstained on prose. Adaptation improved choice accuracy and reduced calls relative to direct, but failed citation verification on every prose case. The branch route was the only one to verify a conflict escalation and required more model work. All routes structurally returned decisions; most failures concerned choices or citations. Median verifier overhead was under 2 microseconds because it checks fixture labels and set equality. It is not a measure of real semantic verification. Exact citation-set scoring is deliberately strict and may penalize plausible alternate support. Inspect the recorded choices and citations before generalizing. The prose cases require interpretation and include situations where a deterministic abstention is safe but incomplete.

~~~bash
python research/alterbench/sufficient.py --out /tmp/alter-sufficient-new.json
~~~

## Release checks and evidence still required

85 Fedora tests, Ruff lint and formatting, dependency consistency, a clean frontend build and the local Chromium workflow smoke passed. The release scan reported zero npm advisories and no known vulnerabilities in the pinned Python requirements. One existing Starlette test-client deprecation warning persists. Treat advisory scans as dependency checks within their coverage. The PRD and original ALTERBench manifest and JSONL retain their hashes.

Independent human label review, the gated held-out evaluation, genuine paired human timing and genuine personalized relevance judgments remain incomplete. Start with the [worksheet](../research/alterbench/WORKSHEET.md) and [timing protocol](../research/alterbench/TIMING.md). Keep held-out labels sealed until the independent review gate is satisfied. Gemini account verification is optional and pending. Release conclusions concern engineering and the stated exploratory comparisons.
