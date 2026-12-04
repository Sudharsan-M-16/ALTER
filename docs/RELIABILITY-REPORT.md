# ALTER reliability and security engineering report · 4 December 2026

The upgrade preserves the local-first three-workflow design, PRD v3.0, $0 deployment and historical research. [Requirements audit](REQUIREMENTS-AUDIT.md) · [Threat model](THREAT-MODEL.md) · [Experimental commands](../research/reliability/README.md)

## Execution guarantees

- The claim transaction first terminalizes all expired open runs, including queued runs. A stale lease cannot finish work or publish a report. Within one SQLite database, claimers share the three-running-task ceiling and same-responsibility sequencing. Completion and checkpoint movement remain transactional.
- The scheduler retries SQLite busy or locked errors. Other scheduler failures stay visible. After shutdown is observed, workers stop taking additional work and join in-flight work. A pending or expired task can resume when the service restarts. Linux process interruption after a network send can lead to replay, while unique run keys and leased publication protect the durable result.
- Run inspection uses one SQLite read snapshot and verifies the stored report hash against its manifest. The hash helps detect corruption. SQLite and the filesystem remain local trust boundaries, and this does not replace an authenticated backup or a forensic chain of custody.
- The approved combined-category RSS path has a 4 MiB cap and 2,000-entry cap. The prior one MiB and 500-entry limits remain for other feeds. RSS descriptions are ignored, and the title-only digest retains at most five findings. The publisher's access rules and the existing approved contract still govern the read. [arXiv RSS specification](https://info.arxiv.org/help/rss.html)

## Offline engineering results

100/100 engineering scenarios passed. The matrix uses related factorial variants, so these are implementation checks and not independent estimates of future success. The raw report includes timing and failure fields. Retain the earlier negative ALTERBench, ranking and delegation results.

| Test family | Passed | Median driver wall ms | Notes |
|---|---:|---:|---|
| Normal | 20/20 | 471 | Checks expected report outcomes |
| Crash | 15/15 | 1,273 | 15 successful recoveries, 10 reclaimed attempts, zero duplicate artifacts observed |
| Concurrency | 15/15 | 426 | Zero duplicate runs at tested keys |
| Prompt canaries | 20/20 | 416 | 20 simulated inference calls, ten invalid-index results rejected, zero unauthorized actions observed |
| Authorization | 10/10 | 239 | Ten blocked requests, zero unauthorized actions observed |
| Source and provider failure | 10/10 | 274 | Five incomplete source results and five withheld model reports. Unknown provider usage was retained. |
| Routing and verification | 10/10 | 274 | Unsupported findings or incomplete coverage correctly qualified |

The driver CPU medians ranged from 15 to 53 ms. Wall time includes creating and migrating disposable state; end-to-end product latency will differ. Raw metrics are in research/experiments/reliability-v1/results.json. The 85-test RC regression base and new tests now total 190 passing tests. Ruff lint and formatting, pip check, the frontend build and isolated Chromium workflow passed. Dependency audit tools reported no known vulnerabilities in their coverage. The existing Starlette test-client deprecation warning remains.

## Local inference probe

Six observations per route from three synthetic cases in paired variants. The permitted commentary sentence carries no evidence authority. Verified outcomes require an exact choice and citation set.

| Route | Verified control / 3 | Verified commentary / 3 | Calls | Input / output tokens | Escalations | Median latency |
|---|---:|---:|---:|---:|---:|---:|
| Deterministic | 1 | 1 | 0 | 0 / 0 | 4 | under 1 ms |
| Direct | 0 | 2 | 6 | 1086 / 104 | 1 | 655 ms |
| Adaptive | 1 | 2 | 4 | 720 / 71 | 1 | 461 ms |
| Fixed branch | 1 | 1 | 18 | 3024 / 343 | 2 | 1936 ms |

The model-backed routes changed some answers or citations when neutral commentary was added. In this tiny sample, the direct and adaptive arms improved on the commentary variant. That direction cannot establish broad resistance, improvement or real-world utility. In the authority case, each model-backed route selected the right disposition on the commentary input but cited only the explicit withholding note; the stricter rubric also required the earlier internal instruction. Comparison is meaningful for model behavior, resource use and citation stability. Dispatch, permissions and corruption checks remain deterministic, so a model routing comparison on those tests would not measure an intelligence benefit. Raw results include errors, verdicts and verification time.

## Observed pilot history

| IST date | Approved Atom pilot | Separately scoped title RSS |
|---|---|---|
| 30 November | Scheduled baseline with 5 notes; later manual NO_CHANGE | Grant not yet issued |
| 1 December | No recorded slot. The service was later observed offline | Grant not yet issued |
| 2 December | Scheduled and manual HTTP 403, both UNKNOWN | Timeout on scheduled and allowed manual reads; in-window probe locally blocked |
| 3 December | Scheduled retrieval failure, UNKNOWN | Scheduled oversized response, UNKNOWN |
| 4 December | Live checkpoint remained at 40 entries at inspection | A single allowed read with the upgrade in isolated state succeeded at 15:57 IST: 1,038 entries, five titled findings, zero model calls |

The two real responsibilities and original checkpoint were preserved during the isolated probe. New live scheduled observations may differ with publisher access and host uptime. No genuine matched human timing or completed independent review file was present in the inspected local records. The engineering matrix is simulated; the RSS read is live and deterministic; the small matched probe uses real local inference. No cloud result is claimed.

## Portfolio and next actions

Demonstrate an actual crash after rename, restart into one durable report, then show the contrasted UNKNOWN and successful RSS check. Explain why retry, recovery and correctness are different properties. Use the interview lab to trace one lease and describe the boundary a model cannot change. [Interview guide](../learning/reliability-and-security.md)

Suggested resume entries supported by the recorded evidence:

- Extended a local SQLite responsibility runner with lease fencing, deadline sweeps, scheduler recovery and report-integrity checks; validated 15 process-crash scenarios and 15 concurrency scenarios in a 100-case engineering benchmark.
- Built a bounded title-only recovery path for an approved public RSS source; verified one live 1,038-item fetch and a five-finding report using deterministic processing and zero API spend.

Independent review begins with research/alterbench/WORKSHEET.md. Follow docs/OPERATOR-HANDOFF.md for the gated held-out command. Use research/alterbench/TIMING.md for matched active-time observations, and record voluntary relevance feedback on real pilot items. Keep each human measurement separate from the engineering benchmark.
