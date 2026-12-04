# Implemented architecture

The reliability upgrade sweeps queued deadlines before claiming, retries SQLite contention, stops new claims at graceful shutdown, and checks report integrity inside a consistent read transaction. The combined authorized title RSS window has its own capped input bounds and separate history. For recovery behavior, telemetry limits and explicit residual risks, see docs/RELIABILITY-REPORT.md and docs/THREAT-MODEL.md.

The title-only fallback is a separate RSS source and responsibility. Its contract enforces an isolated feed grant and a five-finding display cap. ArXiv slots now share a persisted 15-second dispatch interval inside each database as well as source-specific cooldowns. A valid empty RSS read can establish a baseline. An unavailable read yields UNKNOWN and does not move the checkpoint. Refer to docs/RELEASE-RC1.md for the scope of the live checks and ranking experiments.

Source reads carry sanitized failure categories. A valid Retry-After on a retriable response can extend the persisted source cooldown. A retry still requires time before both the deadline and grant expiry. HTTP 403 yields actionable unavailable coverage. The current worker's source slots are per source or repository; arXiv deployments with multiple simultaneous subscriptions must also enforce the provider's aggregate single-connection rule.

Reading cards annotate title and abstract topic signals separately and use curated, concept-specific learning cues. The reading-card enrichment never controls ranking or approval. The public ranking and route probes run offline from versioned snapshots and access only loopback models for inference.

The optional compile-local CLI accepts a natural-language objective and issues one schema-constrained call to the configured local Ollama model. Only template identity and a verbatim keyword can be proposed; the compiler emits an inert draft and reserves local quota. The live documentation registry now includes JSON and JSON Lines framing. The personal Radar profile uses one vetted arXiv Atom query, author metadata, abstract fingerprints, deterministic project-weighted term matches and at most five reading notes. A changed abstract can trigger a finding even with an unchanged title. Evidence text and editorial study suggestions remain distinguishable in each card.

The zero-spend deployment tracks explicit human time observations separately from elapsed machine time. Users may record actual seconds on a run. Unmeasured categories remain unobserved. A single eligible item is rendered directly; ranking it requires no inference. Deleting a responsibility removes its private history while retaining anonymous rate-limit counts until the rolling window expires.

Transient read failures can be retried within the approved attempt count, source rate window, grant and deadline. Backoff is persisted so restarting cannot issue an early retry. Multi-request repository reads recheck the current lease and grant before every request.

The CLI and web application share validated Pydantic types, a finite graph template and an evidence verifier. The local deployment uses a single FastAPI process, a scheduler thread, up to three worker threads, SQLite WAL, a React/TypeScript interface built by Vite, and content-addressed artifacts on Linux storage.

```mermaid
flowchart TD
  UI[React or local CLI] --> C[Compile and review immutable contract]
  C --> A[Explicit activation]
  A --> S[Manual or interval trigger]
  S --> R[SQLite queue and fenced task leases]
  R --> G[Scoped public reads or fixture snapshots]
  G --> D[Deterministic selection]
  D --> M[Optional approved inference]
  D --> V[Evidence and coverage checks]
  M --> V
  V --> P[Report and atomic manifest]
  P --> I[Deliverable or review inbox]
  I --> F[Preference proposal and explicit resolution]
  F --> C
```

- **Contracts and plans.** `src/alter/domain.py` validates the schema and limits. Each graph contains independent scoped read nodes followed by synthesis and verification. Kahn's algorithm rejects invalid dependencies. `templates.py` compiles a selected workflow with explicit input fields. Ambiguity produces a list of missing fields. The natural-language objective is descriptive within this bounded template.
- **Runtime.** `store.py` opens short write transactions with BEGIN IMMEDIATE. The immutable versions table and unique slot key bind every run. `worker.py` persists snapshots and task outputs, serializes runs of one responsibility, caps ready work, fences late results, and restores work after lease expiry. A failed check does not move the source checkpoint. Checkpoints retain item IDs and hashes across successful polls.
- **Sources and evidence.** `sources.py` maps finite source IDs to vetted destinations. Connections use public DNS addresses pinned for the connection, TLS hostname verification, byte/time limits, and direct GETs. An unavailable or truncated required source cannot support a quiet result. RSS and Atom titles, exact documentation excerpts, and scoped GitHub observations produce stable evidence IDs. `radar.py` independently checks required claims, exact excerpts, hashes and coverage. `missions.py` aggregates declared criterion labels and exposes ties, missing cells and disagreements.
- **Routing and policy.** Exact work runs locally. A change may invoke one explicitly selected model. No-change runs skip inference. The model returns proposed claims only. `provider.py` handles zero-spend adapters and `quota.py` atomically reserves calls and token capacity separately. `budget.py` is a tested generic monetary ledger for the PRD's future configurable deployments. No paid transport is exposed.
- **Publication.** The verifier's JSON is written by temporary file and atomic rename. A unique database manifest, checkpoint, attempt state and attention event commit together. The canonical report remains in SQLite for export and rendering. File cleanup uses a durable deletion queue. The offline CLI writes a user-selected export directory independently of the durable worker.
- **Interface.** `api.py` binds operations to the local owner with trusted loopback hosts, same-origin mutation checks, a signed HttpOnly SameSite session cookie and a session-linked CSRF header. Decisions are version-bound. Feedback accepts only citation-format changes, and approval creates a new immutable version. An inverse proposal restores the earlier preference. The local OS account is the trust boundary. There is no multi-user deployment mode.

