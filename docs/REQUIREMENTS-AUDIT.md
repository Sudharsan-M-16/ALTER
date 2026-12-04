# Reliability upgrade requirements audit

Status describes the observed implementation and evidence against PRD v3.0 §0A. The original PRD, eight capabilities and long-term roadmap remain authoritative. The upgrade tests the existing release architecture on local SQLite.

| Requirement | Status | Evidence and qualification |
|---|---|---|
| MVP-01 Compile validated drafts | Implemented | templates.py, draft.py and the earlier live local Ollama compiler trace. Missing inputs produce a decision. |
| MVP-02 Explicit immutable activation | Implemented | store.py, activation and expiry tests. A model cannot approve its own scope. |
| MVP-03 Manual and interval scheduling | Implemented | Latest-slot catch-up and unique keys tested, decisions remain tied to a version. |
| MVP-04 Finite DAG and ready-node dispatch | Implemented | Domain validator and dependency tests. Built-in workflow capabilities are finite and reviewed. |
| MVP-05 Bounded parallel tasks | Implemented | Three worker threads, per-contract caps and SQLite coordination. Test overlaps and idempotency at 2–8 competing clients. |
| MVP-06 Route to sufficient intelligence | Partially implemented | Deterministic shortcuts, one selected model, and inspectable reasons. Branch baselines are research comparators. General learned routing and optional reviewer policies need evidence before use. |
| MVP-07 Scoped source gateway | Implemented | Finite allowed sources, byte/entry limits, public destination checks, no redirects, rechecked pagination authority. Official RSS title scope observed live. |
| MVP-08 Verified evidence and coverage | Implemented for the declared extractive rubric | Invalid indices and unsupported citations fail; incomplete sources stay visible. Stored report digest checked when retrieved. Abstract and title coverage remain distinct. |
| MVP-09 Budget, attempts, deadline and cancellation | Implemented | Independent quota and $0 constraints. Lease expiry and budget tests. Provider calls already in flight are best effort. |
| MVP-10 Process-crash recovery | Implemented | 15 process exits around claim, committed task output and post-rename publication. All recovered with one final artifact in each tested run. |
| MVP-11 Inspectable deliverables and inbox | Implemented | Existing Chromium and API regressions. Retry, usage and review metrics distinguish measured values from missing values. |
| MVP-12 Feedback and preference authorization | Implemented for display preferences | Versioned acceptance and reversal tested. Genuine personalization remains unverified. |
| MVP-13 Pause, stop, delete and export | Implemented | Shutdown no longer starts another task after the stop signal is observed. Existing retention/deletion, pause and export tests remain. |
| MVP-14 Real workflows and recurring pilot | Implemented with coverage limitations | Prior three public workflows verified. Live RSS probe recovered title access under enlarged bounded response. Multi-day records include outages and no fabricated quiet status. |
| MVP-15 Scientific baselines and held-out evaluation | Partially implemented | Frozen ALTERBench and earlier matched baselines plus separate engineering matrix. Independent review, held-out scoring and measured human supervision are pending. |

| Upgrade acceptance area | Status |
|---|---|
| Graceful restart, transient SQLite contention, deadline sweep, consistent report reads and corruption detection | Implemented and regression-tested |
| Single-owner threat model, scoped permissions and synthetic authorization canaries | Implemented and evaluated within local scope |
| 100 distinct versioned offline scenarios with observed telemetry | Implemented and executed |
| Research interpretation, genuine pilot longitudinal log, learning guide and portfolio records | Implemented |
| Genuine independent human review, timed productivity and preferences | Unverified; eligible human observations remain missing |
| Broad prompt-injection resilience, distributed throughput, provider-general efficacy and external penetration testing | Unverified; outside the local engineering evidence |

Reproducers, residual risks and operational next steps appear in docs/RELIABILITY-REPORT.md and docs/THREAT-MODEL.md.
