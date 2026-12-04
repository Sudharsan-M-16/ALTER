# v0.1 local release-candidate verification · 30 November 2026

The post-RC1 [requirements audit](REQUIREMENTS-AUDIT.md) records status for every MVP criterion. The [reliability report](RELIABILITY-REPORT.md) carries the 190-test release result, 100-case benchmark, live RSS recovery evidence and unresolved human evaluation gates.

## RC1 closeout

[Release evidence](RELEASE-RC1.md) extends the matrix below. MVP-03 retained the observed pilot checkpoint and scheduler after deployment. MVP-06 comparisons now cover semantic and conflicting inputs. MVP-07 and MVP-08 distinguish authorized title-only RSS discovery from the abstract Atom route, with timeout, cooldown, cap and coverage checks. MVP-14 retains prior live workflow demonstrations, while current RSS recovery remains unavailable. MVP-15 retains the original held-out gate. The final branch passed 85 tests, Ruff and pip check.

## 2 December engineering audit

Integration retest: 84 passed. HTTP 429 now honors valid Retry-After within the existing grant and deadline; the persisted source window keeps a longer cooldown across runs. HTTP 403 records an actionable access denial without an immediate retry. Runtime metrics omit attempt span while a run remains open and count only open review requests.

Verified in the Fedora project environment against branch changes: 82 tests passed (including the inbox ordering and metrics regressions), Ruff lint and formatting passed, and pip check reported no broken requirements. The existing Starlette test-client deprecation warning remains. The PRD and frozen dataset retain their recorded digests.

| Capability area | Evidence and remaining scope |
|---|---|
| Responsibility compiler and authority | Existing structured local draft and contract validation. Activation remains a human decision on an immutable scope. |
| Persistent runtime and recovery | Leases, catch-up, duplicate slot checks and crash tests. Observed catch-up after the local server restart. |
| Adaptive execution | Bypasses unnecessary singleton inference and records route reasons. Broader utility claims require matched real tasks. |
| Evidence and source coverage | Radar retained its checkpoint on HTTP 403. Public source availability and abstract-only verification constrain coverage. Decision Mission's currently vetted references limit its domain. |
| Attention and operations | Open review requests precede open deliverables. Run metrics report retries, observed usage and verification state. |
| Feedback and competence | Approved display preferences are reversible. Personalized routing requires genuine feedback and evaluation. |
| Zero spend and quotas | Local runs used the existing Ollama installation. Gemini remains gated on an authorized unbilled account. |
| Evaluation and reproducibility | AI-assisted audit of 24 permissible cases plus separate ranking smoke. Independent human review, held-out scoring and paired human timing remain open. |

The instrumentation derives metrics from persisted rows without a database migration. Attempt span uses second-resolution first start and last end; it includes retry waits within that span and excludes pre-start queue time. Model reservations can include undelivered calls, so usage coverage is reported separately. Inbox counts describe current rows associated with a run. A grouped duplicate updates its representative run, so these counts do not constitute a historical event tally. The synthetic audit records Python process CPU only; it excludes Ollama CPU and memory. Human measurements remain independent.

**Latest release evidence.** 80 automated tests passed. The local Ollama compiler produced an inert structured draft using 60 input and 18 output tokens. The second live mission verified that JSON Lines fits an independent-line append workload under its explicit criterion. Public GitHub polls recorded a baseline, two verified changes and a subsequent quiet poll. The active personal research pilot produced five reading notes. Evidence paths and the outstanding human gates are in docs/PROGRESS.md. The original verification below records the preceding baseline build.

The repository implements all three workflows and the eight capability areas. Local acceptance evidence and remaining research gates are recorded separately. No Git commit, remote publication, billing change or cloud deployment has been made.

## Commands and observed outcomes

| Check | Outcome |
|---|---|
| `python -m pytest -q` in the project Fedora venv | 76 passed. One upstream Starlette test-client deprecation warning. Includes actual worker process death, denied stale leases, concurrency, quota, evidence, feedback, deletion, attention accounting, persisted transient read retry and mid-pagination revocation. |
| `ruff check src tests research` | Passed on the verified implementation. |
| `python -m pip check`; `pip-audit --no-deps --disable-pip -r requirements.lock` | Dependency constraints satisfied. No known vulnerability was reported for the pinned Python dependency list at check time. |
| `npm ci --ignore-scripts --no-audit --no-fund && npm run build`; `npm audit --json` | TypeScript and Vite build succeeded. npm reported zero advisories in both runtime-only and full dependency checks. |
| Clean-copy install in a new Linux directory and virtual environment | Dependency install, tests, all three fixture CLIs and frontend build succeeded. Chromium then completed the compiled frontend's main user journey on that copy. |
| `python tests/browser_smoke.py --url <disposable-loopback-url>` | Browser compiled, reviewed, activated, closed, returned to a persisted scheduled result, opened evidence, accepted a preference, paused and exported. |
| `python research/experiments/live_smoke.py --out <new-directory>` | Real arXiv, SQLite, PostgreSQL and public GitHub sources, local Ollama inference, and two actual Radar interval slots. Both successful and partial demonstrations remain in the repository. |
| `python research/alterbench/summarize.py research/experiments/paired-dev-001 research/experiments/paired-validation-001` | 72 paired variant outcomes across 24 synthetic cases. The direct route outperformed adaptive on validation. See docs/RESEARCH.md. |

## PRD traceability

| P0 requirement | Where to verify | Qualification |
|---|---|---|
| 01 · compile | templates.py, test_compiler.py, test_product.py | Bounded templates accept structured fields and recognizable natural-language intent. Ambiguous fields produce needs_input. |
| 02 · immutable activation | store.py, test_runtime.py | Inert drafts, explicit version approval, stale activation rejected, active runs bound to a snapshot. |
| 03 · manual and interval runs | runtime tests and live-002 Radar manifests | Unique slot, persisted next due, missed-slot catch-up to latest. |
| 04 · finite DAG | domain.py and test_radar.py | Unknown capabilities, dangling edges, cycles and excessive limits rejected. |
| 05 · bounded parallelism | worker.py and runtime barrier test | Independent reads overlap. Max three concurrent leases and per-contract cap. |
| 06 · routing | worker.py, provider tests, live manifests | Exact work runs in code. Material sets can be ranked by the approved model. Singleton sorting now skips inference. Research ambiguity is surfaced for review. |
| 07 · scoped reads | sources.py, test_gateways.py, test_product.py | Vetted public endpoints, pinned TLS destination, read-only public repository, expired grants and bounded responses. |
| 08 · verified evidence | radar.py, missions.py, fixture oracle, live-001 partial report | Checks authorized IDs, exact excerpts and coverage. Live decision conclusions are limited to the declared rubric. |
| 09 · cost and attempts | budget.py, quota.py, test_release.py and gateway tests | Deployment limits $0/run, $0/day, $0/month. Other monetary ledger behavior tested synthetically. Independent token and request quotas retain unknown use. |
| 10 · recovery | test_runtime.py | Actual subprocess exits after task completion and after artifact rename. Retry does not duplicate the deliverable. |
| 11 · inspectable local UI | frontend, product tests, browser smoke | Six views, source evidence, graph/attempt details, inbox, model usage and export. |
| 12 · feedback | attention.py and lifecycle tests | Accept/reject, inverse preference rollback, stale-candidate rejection, authority preserved. |
| 13 · controls | store.py, product and release tests | Pause, best-effort cancellation with fenced late results, confirmed deletion, anonymous rate accounting and workspace export. |
| 14 · three live workflows | research/experiments/live-002 | Each workflow exercised actual public sources and actual local inference. The repeated quiet Radar activation made zero inference calls. Gemini account-level execution remains unverified. |
| 15 · evaluation | research/alterbench and experiments/paired-* | 30 frozen labeled cases, 24 exercised in developer/validation splits, six held out for independent review. Human active-time comparison and final scoring are pending. |

## What a fresh session should do

1. Start from docs/PROGRESS.md and this record. Use the functioning local application with synthetic data or an explicitly approved public scope.
2. The human label reviewer can run `python research/alterbench/review.py --reviewer <initials> --out <private-review.json>`. Review is resumable and shows no model predictions. Address disagreements by versioning the dataset. Then perform the one-time held-out evaluation described in research/alterbench/REVIEW.md.
3. Collect opt-in active minutes against matched manual cases, including review and failure costs. The app accepts measured seconds for each category. No human effort estimate is inferred from elapsed time.
4. The Gemini comparison requires a dedicated unbilled project, locally provided credentials, verified per-account model availability and an approved public input set. Keep the deployment at zero expenditure if unavailable. A local small-model demonstration and mock cloud tests are already available.
5. Study the contract validator, lease fence, evidence checker and quota reservation. Explain the negative validation result without implying a benchmark advantage on other tasks.

**Limits.** The first live decision template has a small curated reference set. Source coverage is bounded. The research harness tests evidence selection conditional on a compiled contract. User research, workload benchmarks, independent label review and net human time recovered have not been claimed. Software dependency scans report known advisories under their own coverage. They are not a security audit.

