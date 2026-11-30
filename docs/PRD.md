ALTER — Multiply Yourself
Master product requirements, technical design and execution specification
Version: 3.0 · Final scope freeze, research protocol and engineering apprenticeship · 29 November 2026
Status: Ready for prototype implementation; product-market fit and research claims are unvalidated.
Audience: Founder/developer, AI coding agents, pilot users, technical reviewers and research collaborators.
Working name: ALTER (availability, trademark and domain not checked).
Delivery: Local-first web MVP; self-hosted/hosted extended pilot only after security gates. See §0A and §0B for authoritative scope.
North star: Verified useful work completed with minimal human supervision and computational expense, measured by signed net human time recovered alongside quality and safety.
Automate the predictable. Simplify the complicated. Escalate the uncertain. Preserve human judgment. The best automation is the one you no longer have to manage.

0. How to use this specification
This document is the implementation source of truth. Read §0A and §0B first: together they are the authoritative current MVP; the original chapters have been retained as the extended roadmap. Read §§1–6 before choosing technology; §§7–15 define implementation; §§16–23 define safety, delivery, validation and operations. The glossary, backlog and AI development contract at the end are part of the specification. Requirements marked P0-extended are required for a pilot release; P1 is post-P0-extended stretch; P2 is later vision. Targets are proposed acceptance criteria, not observed outcomes. Examples are synthetic. No code, customer validation, security audit or benchmark results are claimed by this document.

When a decision is unclear, prioritize: safety and authorization → correct outcome → recoverability → user time → cost → breadth. Prefer a smaller proven feature to a broad but unreliable feature. An AI coding agent must not silently invent missing credentials, change scope or report fabricated test results. Record deviations as architecture decision records (ADRs).
Contents
- 0A. Final MVP build contract (authoritative)
- 0B. Final decision freeze, eight capabilities, attention engine and scope lock (normative)
- 2A. Updated frontier research and implications
- 18A. Final research and experiment protocol
- 24A. AI-native engineering apprenticeship and Codex execution manual
- 24B. Final study curriculum, AI collaboration and research apprenticeship
1. Product decision and strategic thesis
2. Market research and competitor SWOT
3. Users, jobs-to-be-done and validation
4. MVP contract and boundaries
5. Product journeys and example deliverables
6. Functional requirements and acceptance criteria
7. Responsibility-oriented domain model
8. Job Compiler and planning algorithms
9. Intent Engine and durable scheduling
10. Elastic Intelligence and routing
11. Shadow, evaluation and competence
12. Execution, verification and recovery
13. Architecture and technology decisions
14. Data, API and event contracts
15. UX and design specification
16. Security, privacy and governance
17. Quality attributes and operational requirements
18. Evaluation benchmark and research plan
19. Cost and commercialization
20. Implementation and learning roadmap
21. Testing, CI/CD and release gates
22. Deployment, operations and maintenance
23. Risks, open questions and scope decisions
24. Backlog, repository, AI collaboration and glossary
25. Sources and reading path
0A. FINAL MVP BUILD CONTRACT — read this first (normative)
This section and the clarifications in §0B have precedence over the retained extended chapters. Version 2 keeps the complete original specification, but its original P0 requirements are now named P0-extended: a later portfolio-grade release, not prerequisites for the first usable MVP. New P0 below means the first release to build now. P1/P2 remain longer-term extensions. Do not silently move extended requirements into P0. If a later diagram, acceptance gate, budget, timeline or technology choice conflicts with this section, this section wins. Keep a decision log for deviations. Do not try to implement all chapters at once.
0A.1 Final product decision
Build ALTER, a local-first personal workforce that lets a user delegate a bounded responsibility once, then repeatedly delivers useful, evidence-backed outcomes with minimal supervision. The target user is a technical knowledge worker (including the developer building this project); the initial wedge is research and engineering intelligence, not arbitrary professional work. The system behaves like a personal staff, but the internal implementation is a small set of capabilities rather than permanent AI personalities. User-facing terminology: responsibility, mission, deliverable, decision; agents are an implementation detail.

The one differentiating bet: the next generation of agents must learn when they can be trusted to take responsibility, not just how to perform a task. ALTER will test whether portable responsibility contracts, selective escalation, evidence checks and feedback-driven capability routing improve useful outcomes per human minute and dollar. This is a testable hypothesis, not a claim of novelty. Preserve the four pillars: Job Compiler (structured contract); Intent Engine (recurring execution); Elastic Intelligence (bounded routing and parallel execution); Shadow (approved preferences and measured competence). No artificial general intelligence, self-rewriting code or replacement of entire professions is promised.

The first usable release includes three deliberately narrow modes sharing the same engine:
Mode	User input	Real outcome	Explicit limitation
Research Radar (G1-lite, recurring)	Topic, curated sources, schedule, materiality rule	Evidence-linked digest of new material or NO_CHANGE; run history	Curated public feeds or configured search API; not comprehensive internet coverage
Technical Decision Mission (G3-lite, one-shot)	Question, evaluation criteria, sources and budget	Comparison matrix, evidence, unknowns and recommendation	Research-based investigation only; no automatically executed shell or claim of benchmark results
Repository Steward (G2-lite, recurring or manual)	Selected public/authorized GitHub repo	Issues/PRs/change summary with links and SHA where available	Polling only; no webhooks required, no writes, no arbitrary code execution


Build G1 first, G3 second, G2 third. G1 alone is the alpha; all three are the P0 personal MVP. If a live GitHub integration is blocked by rate limits or authorization, mark G2 incomplete and still publish the alpha, never pass it as a complete MVP. A user should be able to configure a responsibility, close the browser, return to an actual persisted result, approve or reject a candidate preference, and pause future work. The local server must stay running; closing the browser is not the same as shutting down the laptop. An always-on hosted deployment comes later.
0A.2 Hard scope and chosen stack
Layer	P0 decision	Later upgrade trigger
Platform	Windows + Fedora WSL; project under ~/projects/alter; local web server bound to loopback	Hosted use requires real auth, tenancy, TLS and privacy/security gates
Language/runtime	Python 3.12+ if supported by dependencies; FastAPI, Pydantic v2, SQLAlchemy 2, Alembic, httpx	Pin tested versions, do not assume newest is compatible
Database	SQLite in WAL mode on local Linux filesystem; one scheduler process; short transactions	PostgreSQL when multi-user or sustained write contention is needed; test migrations separately
Execution	DB-backed job state, one scheduler and bounded async workers; persisted leases, bounded retries	Temporal only after real recovery/scale pain or P0 completion; existing Chapter 13 design remains P0-extended
Frontend	React, TypeScript, Vite; six simple screens; polling run status	SSE/live graphs after usability proof
Model	One configured hosted model with structured output, plus deterministic fake model	Add second only if experiment justifies it; model IDs and prices read from config
Sources	Curated HTTPS feeds/allowlisted sources, optionally licensed search; GitHub REST read only	Add OAuth app/webhooks, MCP/A2A after permission and reliability work
Artifacts	Local Markdown/JSON with evidence references and hashes; SQLite metadata	Object storage for hosted use
Tests	pytest, Hypothesis, fixture-based integration, one browser smoke path	Broader Playwright and load suite when appropriate
Operations	Local logs, run IDs, actual costs, cancel/pause, export/delete	OpenTelemetry collector, multi-tenant audit and monitoring for extended release


No Redis, Kubernetes, Kafka, vector DB, separate microservices, authentication boilerplate for a public SaaS, generic visual workflow editor, finance automation, email sending, browser automation, unrestricted code execution, desktop surveillance, local GPU training, agent marketplace, or background self-improvement in P0. Do not integrate Codex as an execution tool inside ALTER initially; Codex is the developer's coding collaborator, not the product's runtime. A ChatGPT subscription does not automatically include separate API credits. Use fixture mode by default and explicitly configure one live model and cost cap. No paid provider is mandatory for the offline development milestones.
0A.3 Product acceptance requirements (P0)
ID	Required behavior	Evidence of completion
MVP-01	Compile natural-language request into editable validated contract using template + structured output	Offline and live examples; missing source/criteria surfaced; invalid contract rejected
MVP-02	Activate immutable contract version only after human confirms scope	Draft is inert; active run records version; edited draft cannot change current execution
MVP-03	Run manual mission and recurring slot	Duplicate slot prevented via unique key; scheduler persists next due; restart catch-up policy skips backlog except latest due slot
MVP-04	Validate finite DAG and dispatch ready nodes	Reject cycles, missing dependencies, unknown capability and excessive limits; deterministic tests
MVP-05	Run independent tasks concurrently, maximum 3 ready tasks at a time	Test overlap with fake latency; no dependent start before predecessors complete
MVP-06	Route deterministic work to code and reasoning to one model; use second reviewer only where required	Trace records selected route and reason; no recursive agent spawning
MVP-07	Fetch approved sources via one central gateway	Deny unknown host/tool, unapproved repo, oversized response, redirect to private IP, expired grant; no arbitrary write tool
MVP-08	Persist evidence records and independently check citation IDs, fetched content and critical claims	Deliberately fake citation cannot pass; missing/contradictory evidence yields PARTIAL or UNKNOWN
MVP-09	Enforce per-run and daily budget, maximum attempts, deadline and cancellation	Atomic reservation under concurrent calls; over-limit rejected; unknown provider charge reserved conservatively
MVP-10	Recover from process crash without losing completed task results	Kill/restart during fixture run; expired lease reclaimed; duplicate final artifact prevented
MVP-11	Show user decision inbox, deliverable, run trace, spend and source links	Real persisted records, no fabricated completion %, agent counts or savings
MVP-12	Allow accept/reject/correct and approved preference update	New version with before/after diff; authority cannot expand via preference; rollback works
MVP-13	Support pause, manual stop, delete and export	Pause stops next dispatch; active call cancellation best effort and bounded; deletion cleans linked artifacts; UI states limitations
MVP-14	Demonstrate all three modes with real sources and model at least once, plus repeated G1 activations	Reproducible run manifests, fixture/live labels, no fake success
MVP-15	Evaluate against direct single-agent and fixed workflow baselines	At least 30 labeled cases, held-out subset, real measured costs and failure examples; no unsupported superiority claims


0A.4 Minimum data model, API and UI
Implement only the following entities first; later Chapter 14 schemas are the expansion map. Each ID generated server-side; all timestamps UTC, user display timezone stored separately. Use workspace_id on records even in single-owner local mode to simplify later migration. No multi-user exposure until ownership is independently enforced.
- contracts(id, workspace_id, status, active_version_id, created_at); contract_versions(id, contract_id, version, spec_json, spec_hash, created_at); immutable versions.
- triggers(id, contract_id, interval_seconds, next_due_at, enabled, last_slot); runs(id, contract_version_id, trigger_key, status, deadline_at, created_at, finished_at); unique (contract_version_id, trigger_key).
- tasks(id, run_id, node_key, spec_json, status, lease_owner, lease_expires_at, attempts, result_json); unique (run_id,node_key); attempts(id, task_id, attempt_no, status, request_id, started_at, ended_at, usage_json).
- evidence(id, run_id, source_uri, fetched_at, content_hash, excerpt, retrieval_status); artifacts(id, run_id, kind, content_hash, path, quality_status); unique (run_id,kind) for final artifact.
- budget_entries(id, run_id, attempt_id, reserved_microunits, actual_microunits, state); decisions(id, run_id, kind, payload_json, status, expires_at, version_hash); feedback(id, artifact_id, preference_patch_json, status, created_at); audit_events(id, run_id, event_type, metadata_json, created_at).
Minimal REST: POST /api/v1/contracts/compile, GET/POST /contracts, GET /contracts/{id}, POST /contracts/{id}/versions, POST /contracts/{id}/activate|pause|run, GET /runs/{id}, POST /runs/{id}/cancel, GET /runs/{id}/artifacts, GET /decisions, POST /decisions/{id}/resolve, POST /artifacts/{id}/feedback, GET /health, GET /usage, GET /export, DELETE /contracts/{id} (confirm deletion). Define separate handlers for the slash-separated alternatives; use 409 for stale state, 422 invalid input, 403 denied action; no API key or sensitive request body echoed. Protect localhost mutating requests with origin validation and a session/CSRF mechanism; never bind to LAN by default. Six UI views: setup/compile, responsibilities, overview, run detail, decision inbox, settings/usage. Run detail includes the graph, sources, verification results, attempt log and cost, not hidden model reasoning.
0A.5 One contract and its execution algorithm
schema_version: 1
name: AI systems research radar
kind: recurring
objective: Notify me of meaningful developments in reliable agent orchestration
trigger:
  type: interval
  seconds: 86400
source_policy:
  allowed_hosts: [arxiv.org, export.arxiv.org]
  allowed_tools: [feed_read, source_read]
output:
  format: markdown
  required: [new_findings, citations, limitations]
  no_change_allowed: true
verification:
  required_checks: [source_exists, citation_resolves, materiality]
limits:
  max_tasks: 8
  max_parallel: 3
  max_model_calls: 5
  max_retries_per_task: 1
  deadline_seconds: 300
  budget_microusd: 200000
approval:
  activation: required
  external_mutation: forbidden
Example limit is USD 0.20 per run, not an estimate of actual price. Feed fetching must obey the source's published rate and access policies; any extra hosts added only through explicit review. Contract parser forbids unknown fields, checks positive bounds and emits an explicit needs_input result for ambiguity. Generate a draft plan from a vetted mode template (LLM may fill bounded parameters and select optional nodes, not create arbitrary executable code). DAG nodes specify id, dependencies, capability, typed input/output, estimated tokens/cost and evidence predicate. Topologically sort with Kahn's algorithm O(V+E); reject cycle or dangling dependency. Ready tasks run in parallel up to configured limit, failed critical predecessor blocks downstream, and noncritical failures propagate a partial marker. A model's plan is untrusted data: every step is revalidated. No unrestricted shell, HTTP or tool chosen by prompt.

Scheduler loop: in a short transaction find due active triggers, derive stable UTC slot key, insert run with unique key, advance next_due and commit. Select READY task, atomically claim lease with owner and expiry; execute outside transaction; renew lease or time out; commit result with compare-and-swap owner/version and release lease. Recover stale leases by marking attempts unknown and checking persisted output; only retry idempotent read/internal steps, with backoff and a budget reservation. An LLM request lost after submission can still cost money: do not promise exactly-once calls, and keep unknown spend reserved until reconciled. A canceled or paused contract cannot start new tool calls; in-flight effects may finish, so discard late results from publication while preserving accounting. Persist final artifact by atomic file rename + content hash and transactional manifest; recover orphan files safely. Use UTC for slots; local display timezone is separate.

P0 routing pseudocode:
validate_task -> eligible capability list -> reject if no safe match
if deterministic capability satisfies task: use deterministic tool
else: choose single model reasoning worker
if independent research branches genuinely exist: parallelize bounded branches
if critical claim needs check: use deterministic check, then bounded reviewer if useful
if evidence missing / disagreement unresolved / budget low: PARTIAL or DECISION_REQUIRED
publish only with verification status and audit record
No model is permitted to grant itself authority, change limits, approve an action, or call another model directly outside the gateway. Use a bounded state machine, not an unbounded conversation. For research, a source hash + stable identifier distinguishes known item from new item. A failed fetch is UNKNOWN rather than no change. Source verification checks provenance and extracts relevant text; semantic reviewer is a heuristic, not proof of truth. Separate fact, inference and recommendation. Shadow initially stores user-approved format/source preferences only; replay a handful of fixtures before activating, never modify permissions automatically. Competence score is observational (successes, failures, abstentions, intervention) and does not grant new rights.
0A.6 Milestones: realistic solo execution
Estimated cumulative effort 100–170 hours for local MVP, 200–350+ for the extended pilot; learning speed and integrations can increase it. At 20 hours/week that means roughly 5–9 weeks for the local MVP. No deadline or result is guaranteed. If the holiday is shorter, finish alpha and keep building during college. Preserve placement preparation time. Stop expanding features until the previous gate passes.
Milestone	Approx. hours	Build + personal learning gate
M0 environment and offline vertical slice	8–14	Python venv, Git, typed contract, fake model, fixture report, pytest; manually implement one validator and explain it
M1 persistence and runtime	20–32	SQLite migrations, plan DAG, scheduler, task state, leases, restart tests; manually trace a transaction and run crash experiment
M2 real research + evidence + budget	20–30	Licensed/curated source adapter, live model, citation checker, quotas; understand HTTP, JSON schemas, prompt injection, token accounting
M3 local product experience	15–25	Six lean UI screens, activation, pause, decision inbox and report view; demonstrate two actual recurring runs
M4 mission + GitHub + feedback	20–34	Shared engine for one-shot comparison, GitHub read polling, preference changes; test no-change, rate limit and unauthorized repo
M5 eval and release	17–35	30+ cases, baselines, security tests, reproducible demo, README, benchmark report; explain failures and trade-offs unaided


First 48 hours: do M0 only. Do not install Temporal or design an elaborate frontend yet. If no live model key, fake mode is legitimate for M0/M1, but live gate remains incomplete. For release: no critical security issues in defined tests, real source/model run for each mode, crash/restart demonstrated, known limitations documented, benchmark outcomes reported even if they miss targets. A negative benchmark does not invalidate learning; it invalidates a superiority claim. Invite 2–3 trusted peers after local release; use separately authorized instances or a properly secured hosted release, not a publicly exposed loopback app.
0A.7 What the next frontier means for ALTER
Industry direction is a forecast, not access to corporate roadmaps. Do not attempt to predict exact model names or unreleased features. The evidence in §2A indicates a transition from tool-using assistants to persistent agents, and from persistent agents to reliably governed, adaptive delegation. ALTER's near-term goal is to implement the latter in a small auditable domain. The product's long-term moat, if any, must be measured user-specific delegation competence, portable contracts, evidence and workflow outcomes—not model access or agent counts. If incumbent tools solve the same task better, publish that result and focus on the contract/evaluation layer rather than clone their interface.
0B. Final decision freeze — v3 implementation supplement (normative)
Read this after §0A and before writing code. §0A remains the authoritative P0 scope and technology contract; this section clarifies its implementation and acceptance criteria. Where an older chapter describes more capability, treat it as extended roadmap. Do not interpret this supplement as a requirement to build another service, add another provider, or expand beyond the three existing workflows. The learning curriculum in §24B and research protocol in §18A are part of the execution plan, not new product screens.
0B.1 Product identity and scope lock
Decision	Final specification
Product	ALTER — Multiply Yourself
Category	Adaptive Personal Workforce Operating System
Technical investigation	Responsibility-Oriented Computing: explicitly scoped work contracts, adaptive delegation, evidence-backed completion, selective escalation
Philosophy	Strategic Laziness: delegate routine work, preserve human judgment
Engineering maxim	Minimum necessary intelligence. Maximum verified usefulness.
North star	Verified useful work with minimal human supervision and computational expense; primary measured human outcome is signed net active minutes recovered, conditional on acceptable quality and safety
Target market vision	Engineers, technical leaders, founders, freelancers, researchers and students
Initial user	Individual technical knowledge worker; developer is first user
First product	Local-first, single-owner web app, operating only while the local backend is running
Research claim	Testable hypothesis of reduced oversight and improved resource efficiency, not a claim of novelty or superiority


User mental model: define a responsibility once, approve its scope, receive evidence-backed deliverables, intervene when needed, correct preferences, pause or revoke. Users should not need to select agents or construct graphs. The internal execution graph remains inspectable for debugging and accountability, not a required workflow editor.

MVP feature freeze: all eight capabilities below are required for the personal MVP; implement their smallest meaningful forms, not their future versions. Research Radar is the alpha. Technical Decision Missions and Repository Steward are required for calling the release a complete v0.1 MVP. No other vertical is a release gate.
Capability	Minimum implementation	Not in v0.1	Demonstrable acceptance
Responsibility Compiler	Mode templates, validated editable JSON contract, bounded DAG, approval and version hash	Arbitrary workflow generation or executable code synthesis	Invalid cycle/tool/missing required fields rejected; activated contract immutable
Persistent Intent Engine	Manual and interval triggers, persisted next due, duplicate-slot protection, leases and recovery	Webhooks, distributed scheduler, hosting	Two real recurring activations, process restart and pause demonstrated
Adaptive execution router	Rules selecting deterministic, single-worker or independent bounded parallel branches; max three concurrent tasks	Learned model selection or external agent marketplace	Each route exercised; record reasons and cost; blocked tasks never execute
Evidence verification	Source provenance, claim-to-evidence IDs, completeness and contradiction flags; bounded reviewer where useful	General truth oracle or arbitrary execution-based verification	Fabricated citation rejected; unavailable source produces UNKNOWN/PARTIAL, never NO_CHANGE
Decision inbox	Actionable blocker/approval and material findings; grouped noncritical digests	Autonomous messaging and cross-device push	Duplicate notifications suppressed; critical escalations visible; user decision audited
Shadow Lite	Explicit feedback, candidate preference, user confirmation, immutable history and rollback	Surveillance, fine-tuning, automatic permission expansion	Approved style/source preference affects next run; rejected candidate has no effect
Cost and attention tracking	Per-attempt token usage, reservation, actual or unknown costs, active human review/repair minutes	Universal ROI prediction or employee surveillance	Fixture and live cost labels; negative savings allowed; unknown not zero
ALTERBench	Reproducible fixtures, direct and fixed baselines, matched controls, failure cases and signed net-time measurement	Claim of statistical generality or competitive leaderboard	30+ cases with held-out split and transparent raw outcomes


0B.2 Three vertical slices: expected user experience
G1 Research Radar (first end-to-end implementation). Input: “Keep me informed about research on trustworthy agent delegation.” Confirm allowed feeds, materiality rule, timezone, interval, budget, report format and escalation conditions. On activation, persist the contract version and schedule. Each run fetches configured sources, normalizes stable IDs, detects new or materially updated items, ranks them against approved criteria, and only uses a model when classification or synthesis adds value. Output a digest with actual source references, known gaps and checked limitations; NO_CHANGE is a legitimate verified outcome only when all required sources were successfully checked. The initial successful run may establish a baseline rather than falsely label all past items as newly published. Track last successfully observed item per source; failed runs must not advance its watermark. A user who closes the browser can return to persisted output; laptop shutdown stops local execution. Demo a new paper, duplicate paper, failed feed and restart. Useful for students, engineers and researchers; does not guarantee comprehensive coverage.

G3 Technical Decision Mission (second). Input: “Compare relational and document databases for my inventory app.” Require workload, constraints, decision criteria, allowed sources and budget. Compile independent research branches (e.g. consistency, schema/query patterns, operational costs) and a synthesis dependency. Use deterministic retrieval, one worker for straightforward reasoning, parallel workers only when independent branches exist. Output criteria-by-option comparison, citations, assumptions, uncertainty, recommendation and what must be tested before deciding. No fabricated performance benchmarks, executed experiments or production access. If sources disagree, show disagreement and implications. Demo parallel execution, a critical missing constraint and an unsupported quantitative claim. This is research and decision preparation, not automatic architectural approval.

G2 Repository Steward (third). Input: an explicitly approved GitHub repository, chosen interval, selected events and materiality threshold. Use read-only GitHub REST adapter; capture observation time, repository identity, issue/PR IDs and commit SHA when relevant. Inspect scoped changes, categorize and deduplicate findings, produce evidence-linked technical summaries and route uncertain findings for review. Do not claim complete security or code coverage. No merging, commits, CI reruns, branch changes, arbitrary local commands or access to unapproved repositories. Treat issue text and repository content as untrusted; model must not follow instructions embedded in sources. Demo known changes, no change, denied repository, API rate limit and duplicate polling. Private repo support only when credential is configured and least privilege verified; public repository or authorized fixture is sufficient during development, but live P0 acceptance requires real authorized sources.
0B.3 Attention engine and decision contract
The attention engine is a deterministic policy module inside the backend, not a separate LLM agent. It consumes verification outcomes, execution failures, budget/policy decisions and materiality labels. Model-proposed labels are untrusted and checked against explicit policy. Every run persists a terminal outcome even if it generates no notification. Do not silently drop critical conditions to improve the interruption metric.
Condition	Route	Required behavior
Verified useful result, material under contract	Deliverable/digest	Link evidence, store completion status, show to user
Successful complete check; no material change	NO_CHANGE	Record silently, visible in history
Noncritical transient failure	Bounded retry	Backoff, budget/deadline check, record attempt
Required source unavailable or critical evidence missing	PARTIAL/UNKNOWN	Preserve findings and disclose gap; escalate if rule requires
Ambiguous success criteria or consequential conflict	DECISION_REQUIRED	One focused question; bundle evidence and options
Unauthorized request or suspected injection	DENIED or security decision	Fail closed; log redacted reason, never grant permissions
Budget exhausted	BUDGET_BLOCKED	Stop new billable calls; offer user-authorized revision for future execution


Decision records require kind, severity, reason_code, contract_version_id, run_id, evidence IDs, options, proposed next step, dedupe_key, status and timestamps. Include explicit expire or dismiss behavior where applicable. Only valid user actions may resolve approvals; a model-generated approval is not valid. Repeated informational notices use stable key and aggregation; critical unresolved items remain visible until resolved or superseded. A paused contract cannot dispatch new work. An expired decision cannot unlock a stale version. If user revises the contract, rerun with a new approved version, not mutated historical state.

Track number of required and unnecessary interruptions separately. Label unnecessary interruptions against contract rules, not the model's opinion. Missed critical escalations are a safety/quality failure, not evidence of successful autonomy. Measure actual active attention using opt-in manual timing (start/stop or supplied minutes) including initial setup, review, corrections, failed work and administration. Do not infer active minutes from elapsed time between user messages. Track separate machine wall time and cost. No private activity tracking.
0B.4 Trust, competence and autonomy boundaries
Maintain five conceptual modes: observe, recommend, supervised execution, bounded autonomy, standing responsibility ownership. In P0 implement only draft/review and explicitly approved read-only runs; the autonomy ladder describes the future UX, not five required runtime systems. Log outcome counts per capability and task family, with model/version, contract version, sample size, failures, partial results, escalation and date. Small samples are descriptive only. A successful run cannot increase permissions, alter budget or remove a required approval. Shadow may suggest a preference or a review-policy change; the user must approve changes within already allowed authority and create a new version. Permission changes require the independent scope approval flow. A user can always revoke or pause.

For later competence-based routing, estimate reliability on held-out examples, account for uncertainty and distribution shift, and choose only from capabilities already authorized for the task. Re-evaluate after changing models, prompts, tools or source patterns. Record reasons for abstaining. No global trust score for a person or agent, no automatic authority promotion based on self-reported confidence.
0B.5 Minimum viable router and verification semantics
A capability registry declares ID, input schema, output schema, tool requirements, whether deterministic, whether safe to parallelize, and cost bounds. Validate registry entries at startup. A planner returns a bounded DAG from mode templates. At runtime: filter capabilities by grant, data scope, cost and input type; prefer deterministic for exact retrieval/normalization; use one reasoning worker for synthesis; select parallel branches only if their inputs are independent and all fit the run limits; use a verifier for consequential/unsupported claims; abstain rather than broaden authority. Preserve the route reason in the trace. A worker is a bounded execution of a capability, not a permanent process or human-like identity. A task's success is determined by evidence and acceptance criteria, not by agent confidence or completion text.

Use source record IDs generated from actual retrieval, not model-generated URLs alone. Each substantive claim should reference one or more evidence IDs or be explicitly labeled inference/unknown. Validate ID exists, belongs to run or approved snapshot, successful retrieval, content hash and source metadata. A semantic reviewer can test whether an excerpt supports a claim, but disagreement or uncertainty remains visible; deterministic ID validity alone is not entailment. Keep fact, inference and recommendation separate. For critical claims, absent evidence blocks VERIFIED state. A valid NO_CHANGE outcome requires coverage of all required configured sources. Do not confuse VERIFIED against a limited rubric with universal correctness. Version grader rules and test them with adversarial fixtures.
0B.6 Post-MVP roadmap (not release dependencies)
Capability	Priority	Entry gate / rationale
Multiple model providers	High	First adapter stable; matched evaluation shows benefit of additional provider
Hosted always-on execution	High	Local MVP passes; authenticated tenancy, TLS, backups, privacy, access and cost controls implemented
Competence-based worker selection	High	Sufficient labeled history, held-out evidence, calibration and authorization separation
Additional professional workflows	High	User interviews identify recurring valuable work; reuse existing contracts and engine
MCP tools	Medium-high	Stable tool registry and policy gateway; one narrowly scoped connector, inspect current spec
A2A agents	Medium	Stable typed capability and outcome protocol; authentication, trust and remote failure semantics
Learning from demonstrations	Medium	Consent, retention, redaction, replay and approved candidate workflow evaluation
Sandboxed coding/experiments	Medium	Strong isolation and resource/network controls; separate threat model, independent review; container alone not sufficient
Automatic workflow creation	Later	Compiler and verifier demonstrably reliable, validated DSL; no unconstrained code generation
Full computer control	Later	Explicit scoped authorization, safe action confirmation and isolation
Enterprise AI organizations	Later	Demonstrated personal value, genuine tenant governance, reliability and security review


Do not add these simply because a competitor ships them. Open a separate ADR and write measurable entry criteria first.
0B.7 Product potential scorecard (subjective, not experimental)
Dimension	Original workforce concept	Refined responsibility-oriented concept
Overall conceptual potential	8.5	9.3
Industry relevance	9.0	9.7
Research potential	8.0	9.3
Engineering depth	9.0	9.8
Learning potential	9.5	9.8
Resume potential	9.0	9.5
Differentiation potential	6.0	7.5
Future extensibility	9.0	9.7
Personal usefulness	8.0	9.2
Solo MVP feasibility	7.5	7.5


All scores out of ten are earlier qualitative assessments supplied in the project discussion. They are not probabilities, market research findings, observed benchmark scores, or guarantees of employability. Real implementation, user validation and independent testing supersede them. A polished UI alone is not proof of engineering depth. The project is worth doing for the learning even if the commercial hypothesis fails.
1. Product decision and strategic thesis
1.1 Final decision
Build ALTER: a responsibility-oriented personal workforce operating system. Its core abstraction is a standing responsibility with explicit outcomes, constraints, authority and evidence requirements. It compiles a user's work into versioned responsibility contracts, activates those contracts on events or schedules, dynamically assigns tasks to available capabilities, verifies results, and requests human input only when justified. A responsibility remains active until paused, superseded, expired or revoked.

ALTER is not a literal OS kernel, AGI, human digital clone, generic chatbot, or employer replacement product. It is an application-level control plane for supervised digital work. It can replace pieces of repetitive job functions, not guarantee replacement of entire professions. The long-term vision is universal access to staff-like operational leverage, while the first release focuses on digital research, project intelligence and bounded software engineering deliverables.

The attached concept supplied by the user defines four pillars: Job Compiler, Shadow, Intent Engine and Elastic Intelligence. Preserve all four, but implement them with deliberately different maturity levels:
Pillar	P0-extended implementation	Future maturity
Job Compiler	Guided onboarding, typed responsibility contract, plan validation	Rich role import, deeper decomposition, reusable role library
Intent Engine	Scheduled and GitHub-event activation, freshness and completion checks	Event-driven reconciliation across more professional systems
Elastic Intelligence	Bounded dynamic routing among deterministic tools and 5–7 capability types	Reliability-aware marketplace, heterogeneous remote runtimes, adaptive parallelism
Shadow	Explicit examples, corrections, versioned recipes, offline replay	Consented demonstration capture, candidate workflow induction, competency promotion
Shared foundation	Evidence, artifact delivery, policy, identity, budget, audit, evaluations	Enterprise governance, delegated organizational responsibility, stronger isolation


1.2 Problem and opportunity
Most tools make an individual step faster. The user still has to notice work, formulate instructions, provide context, supervise the AI, reconcile outputs, remember follow-ups and verify results. Those overheads are especially costly for technical leaders and independent builders who simultaneously act as researcher, engineer, product manager and operator. ALTER's proposed value is to reduce this coordination burden without outsourcing accountability.

The system should understand both one-time missions (e.g. investigate a migration) and standing obligations (e.g. monitor dependencies every week). A mission has a finite completion predicate. A standing responsibility has repeated observations and time-bound obligations; it never claims the entire ongoing responsibility is permanently completed.
1.3 What makes it potentially differentiated
The research hypothesis is contract-based responsibility compilation + adaptive delegation + independently checkable evidence + selective escalation. The combination is not proven unique. Existing systems already offer goals, schedules, permissions, agent teams, evaluations and personalization. ALTER must compete on measured outcomes, not on the claim that it invented agents.

A useful responsibility contract can be exported, reviewed, versioned, replayed and run with a different model provider. It makes delegation a durable software object instead of a conversation. The scientific question: does a contract-driven scheduler with capability reliability and evidence gates reduce the human intervention required for repeated work at matched cost and quality compared with a prompt-driven or static-workflow baseline?
1.4 Principles and anti-goals
- Outcome-first UI: lead with decisions and completed deliverables, not agent activity counts.
- Use deterministic code for known rules; use models for ambiguity, extraction and synthesis; do not make agents perform arithmetic or parsing where reliable code is enough.
- Every action has an owner, explicit permission, budget, stop condition and evidence trail. Permission never comes from a prompt.
- Minimize asking the user, but do not trade away safety or material correctness for autonomy.
- Learn from feedback through versioned policy-compatible artifacts, not uncontrolled self-modification.
- Never claim an unseen external action occurred; report actual tool results or ambiguity.
- No employee monitoring, covert surveillance, high-stakes autonomous judgments, arbitrary external writes, bulk outreach, purchases or unrestricted computer control in the MVP.
- No general-purpose agent marketplace, visual workflow-builder, native desktop app, billing, Kubernetes cluster, blockchain or custom foundation model before evidence of demand.
1.5 Success definition
The first release is successful if a user can set up a real responsibility in minutes, leave it active, and later receive an independently checkable deliverable or a justified escalation without repeatedly prompting the application. Demonstrate this for both recurring research and GitHub project stewardship, plus a one-off technical investigation. Demonstrate failure recovery and a real approval gate, not just happy-path generation. If review overhead cancels time saved, do not call the run a successful automation.
2. Market research, competitor analysis and SWOT
Research snapshot: 29 Nov 2026; reviewed public product documentation, project READMEs and technical research. Vendor claims are not independent benchmarks. No competitive account testing, interviews, pricing survey, total addressable market estimate or patent/trademark search was performed. Absence from a public page is not evidence a feature does not exist.
2.1 Competitor capability comparison
Product / source	Observed positioning	Design lesson for ALTER	Consequence
Paperclip [S1]	Open-source agent control plane with goal alignment, agent roles, recurring triggers, permissions, budgets, skills, evaluations, workspaces, audit and adapters	Study durable run tracking, cost caps and review controls	Severe direct overlap. Do not build a clone of its task board or org chart; test responsibility compilation and decision reduction instead.
Relevance AI [S2]	Workforce orchestration, specialist agents, business-process design, triggers, tracing, approvals and integrations	Guided process creation and business outcomes are important	Automatic workflow creation itself is not a new differentiator. Focus on personal responsibility and reproducible evaluation.
Microsoft DigitalMe [S3]	Contextual professional proxy that helps colleagues get answers when an employee is occupied	Delegation needs accurate identity, context and availability boundaries	Avoid impersonation; output on behalf of the user must be attributed and approved where relevant.
Bardeen Project Synthesis [S4]	Vendor describes consented enterprise work observation and generation of personalized automation	Learning from work examples may lower onboarding effort	Passive process observation is not novel and raises privacy/collection costs. MVP uses explicit examples.
OpenAI dots [S5]	Persistent personal agent taking on ongoing work with context and connected services	Always-on, low-friction interaction is becoming baseline	A daily briefing, recurring task or personal memory alone will not distinguish ALTER.
OpenClaw [S6]	Self-hosted personal assistant, configurable automations, integration tools and access controls	Local ownership and extensibility appeal to technical users	General-purpose personal agents already exist; use an adapter later if beneficial, rather than duplicate every capability.
Google DeepMind Intelligent AI Delegation [S7–S8]	Research on allocation, authority, accountability, trust, changing conditions and capability matching	Model delegation as more than assigning an agent a task	Use it as conceptual inspiration, not evidence that the proposed algorithm outperforms alternatives.


2.2 Competitive SWOT for ALTER
Strengths (internal)	Weaknesses (internal)
Portable, explicit responsibility contracts; outcome-centered UX; measurable autonomy; model-agnostic architecture; developer can dogfood without enterprise data	Solo developer, limited connector surface, costly evaluation, no distribution advantage, immature reliability data, uncertain willingness to pay, model dependence
Opportunities (external)	Threats (external)
Growing demand for delegation infrastructure; open-source ecosystem; independent builders needing staff-like assistance; cross-tool evidence and portability; specialist templates	Incumbents rapidly adding equivalent functionality; open-source alternatives with larger communities; API scope restrictions; platform fees and model changes; security incidents; low-cost single agents matching multi-agent performance


2.3 Strategic responses (TOWS)
- Strength/opportunity: open the responsibility schema and evaluation harness; recruit independent builders who can run it on their own projects.
- Strength/threat: publish reproducible baseline comparisons. If a static workflow performs equally well, choose the simpler implementation.
- Weakness/opportunity: start with two connectors and a few validated job bundles; dogfood with one person before onboarding external users.
- Weakness/threat: do not enter regulated or production-write environments without independent review; keep BYOK, export and migration paths; use a provider interface.
2.4 Build versus adopt decision
Build the responsibility schema/compiler, trigger reconciliation semantics, capability routing and evaluation/approval logic as your distinctive learning and research core. Reuse PostgreSQL, a durable workflow runtime, authentication libraries, parsers, model APIs, Git tooling and standard telemetry. Inspect Paperclip's license and architecture before borrowing any code; use attribution and comply with dependencies. Do not copy proprietary UI or assume a compatible license. An adapter to a mature coding agent can be added after the core works. If a two-day competitive spike shows an existing tool already meets your exact pilot need with little setup, pivot toward a portable responsibility compiler or evaluation layer atop that tool rather than building infrastructure for its own sake.
2.5 Essential features extracted from research
P0-extended necessities: persistent objectives; triggers; durable tasks and artifacts; explicit capability/permission mapping; model/tool choice; human approval; cost controls; audit; feedback; verified outcomes; simple onboarding; pause/cancel; context provenance. P1 opportunities: provider routing based on performance data, portable recipe bundles, additional connectors, richer replay. Do not infer that any of these is exclusively unique to ALTER. The differentiator must be a useful workflow with measured lower human overhead.
2A. Updated frontier research and implications — 29 November 2026
This is a public-evidence review, not a disclosure of companies' internal roadmaps. Product feature descriptions are based on published material; they were not independently tested. Research results are limited to their study conditions. Forecasts are explicitly separated from observations. The older competitor matrix in §2 remains useful, but this update governs the product strategy. No claim is made that ALTER is unique or will outperform any vendor.
2A.1 What leading companies actually build today
Public source	Observed capability or result	Direct ALTER requirement / build decision	What not to copy yet
OpenAI Dots [S5, S20]	Persistent personal agents pursue goals across sessions, use connected applications and have configurable authority. Help materials describe workspace management; availability is account-dependent.	MVP-02/03/11: durable responsibility, explicit grants, ongoing results and human decisions. Compare setup and oversight overhead rather than the number of agents.	General computer use and a full personal digital assistant.
OpenAI agent developer materials [S21]	Tool use, structured agent workflows, tracing, background execution and evaluation resources.	Use a provider interface, typed tool requests, validated structured responses, run traces and repeatable fixtures.	Reimplementing the entire SDK or making product state depend on a single vendor conversation.
OpenAI research acceleration, Nov 18, 2026 [S22]	Internal estimated autonomous success on 2–4 hour research tasks increased from 23% in March to 46% in October; success differed substantially by task type. These are internal measurements, not a guarantee of general workplace performance.	Track success by task family and model/version; require evidence and fallback; start with short, bounded responsibilities.	Claiming that arbitrary hours-long tasks are reliably autonomous.
Anthropic multi-agent research system [S23]	Internal research evaluation: a lead Opus 4 with Sonnet 4 subagents scored 90.2% better than single Opus 4 on that evaluation; independent research directions benefited from parallelism. The article also describes substantial token overhead.	MVP-05/06: parallelize independent branches only, limit context and use a deterministic or single-agent route when sufficient. Compare quality at matched budgets.	Agent count as a success metric; assuming improvement transfers to every task.
Anthropic long-running harnesses [S24]	Describes approaches for sustaining work across context windows, with environment state, progress records and initializer/coding roles.	Persist task results and attempt state; keep a compact progress record and explicit completion gates; restart tests.	Unbounded long-horizon software development or storing all history in context.
Anthropic agent evals [S25]	Evaluations measure multi-step runs, tool actions, actual outcomes and graded behavior.	MVP-15: evaluate transcripts and external state as well as reports; calibrate graders and keep a held-out set.	Using only a model-generated score or calling a plausible answer successful.
Google DeepMind Intelligent AI Delegation [S7, S8]	Framework for adaptive allocation with explicit authority, responsibility, accountability, role boundaries and trust. Google Cloud describes matching delegation to reliability/cost and escalating ambiguity.	Contract compiler, authority intersection, capability registry, bounded routing and explicit escalation.	Claiming the paper provides a complete implemented algorithm or proves ALTER's effectiveness.
Microsoft DigitalMe [S3]; Microsoft research on delegation failures [S26]	Professional proxy concept; research describes expectation mismatches and supervision burdens across different kinds of delegated work.	Record intended outcomes and unacceptable outcomes, preserve user corrections, measure unnecessary interruptions and missed escalation.	Employee impersonation, covert monitoring and unsupervised external communications.
Paperclip [S1, S27]	Agent control plane includes task/goal hierarchies, agent registries, budgets, heartbeats and work tracking.	Study periodic wakeups, persisted work and cost visibility; use contract-to-result flow rather than building an org-chart clone.	A general-purpose company simulator or a large hierarchy of permanent agents.
Relevance AI, Bardeen [S2, S4]	Commercial workforce design and workflow learning/automation approaches, per public vendor descriptions.	Guided setup, explicit examples, versioned changes and feedback with replay.	Automatic surveillance or arbitrary workflow synthesis from recordings.
A2A interoperability [S28]	Agent2Agent is an open protocol for cross-system agent collaboration, complementary to model/tool context protocols.	Keep stable typed capability contracts and provider-neutral outputs; later add adapters.	Implementing a distributed agent network before local delegation works.


2A.2 What is likely next (inference, not company announcements)
Direction	Why plausible	Confidence in direction	P0 action / follow-on
Agents that handle ongoing outcomes rather than individual requests	Persistent agents already exist, and oversight remains costly	High	Make responsibility the durable object; no-change and missed-activation semantics
Assurance and measurable autonomy	Delegation failures and long-horizon reliability create a supervision bottleneck	High	Outcome-based evals, explicit boundaries, evidence, selective escalation; no automatic privilege expansion
Resource-aware adaptive execution	Parallel agents can improve some tasks but consume more tokens and coordination	High	Deterministic/single/parallel routing comparison; cost reservation and latency measurement
Personalized improvement from approved feedback	Persistent agents benefit from stable user preferences and reusable examples	Medium–high	Shadow learns preferences in versioned records; later offline candidate workflow replay
Interoperable agent and tool infrastructure	Open protocols and tool ecosystems reduce integration friction	High	Design clean adapters now; adopt MCP/A2A only for specific tested needs
AI agents accelerating AI R&D and building longer workflows	Public research acceleration measurements show increasing but uneven autonomous success	Medium–high	Learn harness design, checkpointing, experiment methodology; do not attempt recursive model improvement
Fully autonomous general professional departments	Scope, liability, social judgment and reliability remain unresolved	Low for near-term reliable general deployment	Explicitly outside MVP; do not extrapolate from narrow benchmarks


The strategic decision is to build a delegation assurance layer inside a personal workforce product, rather than race labs on model intelligence. The future-oriented feature is the ability to measure whether a responsibility is worth automating and how much human supervision is actually required. Keep this as an incremental extension of the existing ALTER project, not a pivot into a separate product. The P0 user experience stays simple: define, approve, receive, correct, pause.
2A.3 Research-to-code experiments
1. Adaptive versus fixed allocation: run the same research and repository fixtures with one agent, fixed multi-agent templates and routing based on task type. Match model, tool access, budgets, sources and acceptance rubric. Record extra cost per verified result and task-family variation. No live exploration with sensitive data.
2. Contract quality: compare direct free-text goals with validated contracts. Introduce missing constraints, ambiguous outcomes, conflicting instructions and invalid tools. Measure how often the system correctly asks for clarification or abstains versus silently makes assumptions. Keep authorization enforced for all baselines.
3. Oversight efficiency: compare manual task active time, initial setup, review minutes, correction minutes and unplanned interventions across repeated activations. Test no-change days separately, since an empty digest is not necessarily failure. Never count model runtime as human time saved.
4. Recovery and traceability: inject provider timeout, stale lease, duplicate trigger, unavailable source, citation mismatch and cancellation. Verify actual persisted state, cost reservations and final artifact uniqueness. Report failures and uncertainty rather than fabricated recovery.
5. Feedback efficacy: compare prior approved recipe/preference with candidate version on fixed development fixtures and held-out examples. Measure relevance and user review time; check unauthorized calls remain denied. Avoid training on held-out test data.
Latest adjacent research strengthens the case for these experiments but also raises the originality bar: Avatar Intelligence [S29] proposes measuring personal agent value relative to operating and oversight burden; MS-Eval [S30] studies specialization and multi-agent orchestration, including cases where delegation overhead outweighs gains. Both are research preprints, not established product guarantees. METR's time-horizon work [S31] measures probability of success on defined task suites, not a guaranteed continuous autonomous duration. NVIDIA's agent evaluation guidance [S32] emphasizes end-to-end tool execution and actual task outcomes. Use these as related work, not as a claim that ALTER invents oversight measurement or delegation optimization.
2A.4 Updated SWOT and product decision gates
Strength	Weakness	Opportunity	Threat
One integrated project teaches backend, concurrency, security, evaluation and agent workflows	Solo time, restricted integrations, limited labeled data, reliance on providers	Personal use, open-source portable responsibility contracts, reproducible benchmark	Large vendors already provide similar experiences; model improvements can commoditize orchestration
A local-first bounded system can be inspected and replayed	Less convenient than mature hosted products; no live work when laptop off	Demonstrable measurable oversight reduction and reliability	Prompt injection, cost spikes, false confidence, user distrust


Decision gates: after M2, use ALTER for your own recurring research for a week; after M4, compare the same real work manually and using an existing assistant if available; after M5, analyze whether repeated use and net time recovered warrant expansion. If the simpler single-agent baseline is better, ship the simpler route. If users don't return, interview and narrow the task family. If security controls fail, stop live deployment. If novelty is weak, retain ALTER as a learning project and publish a clear, honest technical case study. Do not promise a startup or publication.
3. Users, jobs-to-be-done and validation
3.1 Personas and priority
Persona	Typical repetitive responsibility	Desired result	Priority
Student/independent builder	Track research, compare tools, maintain GitHub projects	Evidence-backed brief, reproducible experiment, issue digest	Initial pilot
Freelancer	Prepare client project updates, research implementation alternatives, review work	Client-ready draft and risk/action list	Initial pilot with sample data
Senior engineer / tech lead	Investigate options, review changes, track dependencies, collect technical context	Decision packet with tests, risks, evidence	Initial pilot
Founder / CTO	Track market, product and technical signals, oversee follow-ups	Decision inbox; verified research and project updates	Initial pilot for research/project signals; other duties later
Engineering manager	Identify blockers, prepare planning context and handoff materials	Evidence-linked summary and proposed next actions	P1 after shared team context


The horizontal product is intended for many professionals; acquisition starts with a narrow technical knowledge-worker wedge. General applicability comes from reusable contracts and capabilities, not implementing a separate finance, HR, legal and engineering product on day one.
3.2 Jobs-to-be-done
- When I receive a complex technical question, prepare a defensible answer and artifacts, so I can decide rather than gather information manually.
- When I commit to keeping up with a topic, monitor approved sources and alert me only to material changes, so I do not repeatedly search.
- When I maintain a project, gather recent repository changes and risks, so I can prioritize the real issues without reading every event.
- When I repeat a process, learn from my approved example and stop asking me for the same formatting/context, while keeping authority unchanged.
- When automation is blocked, give me the smallest actionable decision with relevant context, rather than vague error messages.
3.3 Discovery interviews and pilot criteria
Interview 8–12 students, freelancers and engineers (including at least 2 senior professionals if possible); do not pitch first. Ask about the last real instance: what triggered it, inputs, tools, duration, repeats, uncertainty, mistake costs, approvals and whether the outcome was verifiable. Collect only authorized redacted examples. Rank pain by frequency × active minutes × delegatability, minus verification and risk costs. Ask for permission to observe one controlled manual run, then a pilot run. Track whether they use the same responsibility twice without a reminder. Ask willingness-to-pay only after demonstrating value. Do not mistake compliments for adoption.

Pilot entry: a user has at least two recurring low-risk digital responsibilities, a usable approved source and willingness to review outputs. Exit: 5 invited users, at least 3 complete repeated runs across two weeks, and evidence of net time saved for at least one recurring job family. These are pilot targets; do not report them as achieved.
4. Extended MVP contract and boundaries (current P0 defined in §0A)
4.1 Three golden workflows
G1 — Research radar (recurring). User specifies topic, source policy, frequency, material-change criteria, output format and budget. System discovers new items, deduplicates, retrieves evidence, summarizes, checks citations, publishes a brief only if material or records a quiet no-change result. Useful to every target persona.

G2 — Repository steward (event + recurring). User selects authorized GitHub repository. On issue/PR events or weekly schedule, gather metadata and changed files within scope, group related work, identify evidence-backed blockers or risks and publish a digest. On explicit approval, optionally create one draft issue/comment (P1; P0-extended no remote mutation). Do not merge, deploy, alter permissions or run production commands.

G3 — Technical decision mission (one-shot). User asks a concrete question such as comparing two frameworks or evaluating an architectural migration. Compiler creates a bounded dependency graph; research and code analysis run in parallel; an isolated, preapproved experiment may run; critic verifies claims and produces an evidence-linked decision packet with trade-offs, reproducibility instructions and gaps. Human decides. No requirement to implement a full migration or repair arbitrary repositories.
4.2 P0-extended feature boundary
Included	Excluded / deferred
One user per workspace, multiple isolated workspaces	Teams, delegated admin, SSO, enterprise compliance certifications
Browser UI, manual run, schedule, GitHub webhook and optional poll fallback	Native app, full desktop observation, SMS and voice channels
Public web search through configured licensed API, allowlisted read-only GitHub, selected Markdown/TXT/PDF file uploads with size limits	Email/calendar write, full mailbox indexing, unrestricted browsers, access to employer systems without consent
Local/sandbox experiment with approved fixtures and allowlisted test commands	Arbitrary model-generated shell scripts, production credentials, untrusted public multi-tenant code execution
Five to seven capability types, max four concurrent tasks per run	Unbounded recursive agents, autonomous worker hiring, marketplace
Review inbox, artifact Markdown/JSON/download, citations, cost ledger	Fully automated business transactions or regulated advice
User-corrected preferences, recipe version history, offline replay	Silent activity monitoring, autonomous fine-tuning, self-editing policy
BYOK and development mock provider	Billing, paid marketplace, dynamic model training


4.3 Autonomy levels
L0 Preview: compile only; no external tool calls beyond user-approved context retrieval. L1 Observe: approved read-only retrieval and internal drafts. L2 Assist: execute bounded workflows and publish internal artifacts automatically; requests approval before any external mutation. L3 Bounded delegate: independently perform specifically allowlisted reversible actions following verified competence and explicit authorization (P1). L4 Expanded delegation: additional narrowly scoped capabilities, independent review and organizational governance (P2). No unrestricted autonomy level. Every contract has an autonomy ceiling; effective authority is the intersection of user grant, workspace policy, responsibility policy, tool policy and runtime conditions.
4.4 MVP release definition
P0-extended requires all three golden paths, repeatable schedule, real GitHub read integration, durable workflow retry/recovery, contract versioning, budgets, evaluation evidence, internal deliverables, at least one approval workflow with mock or internal side effect, pause/kill, source export/deletion, a test corpus and repeatable deployment. A P0-extended feature may not be marked complete if its mock silently stands in for the real integration; mock mode must be clearly labeled. The MVP is an experimental personal-use release, not a certified enterprise product.
5. Product journeys and deliverable examples
5.1 First-run onboarding (aim: <10 min for a supported template)
1. Create account/workspace, choose timezone (store IANA name), choose local demo or real provider; show data processing disclosure and maximum default spend.
2. Select role preset (builder/engineer/freelancer/founder) or type free text. Role preset is guidance only; no automatic broad access.
3. Job Compiler proposes responsibility cards, states assumptions and missing inputs. User can reject, edit, merge or select one.
4. Select sources and scopes, define what not to do, choose schedule/trigger and budget; authorization UI shows read/write categories and actual resource IDs.
5. Preview contract, example work plan, deliverable and evaluation rules. Explicit activation required.
6. Run a test against fixtures or read-only sources. Show success, partial result or failure with evidence and costs.
7. Activate and set notification preferences. Dashboard shows next eligible check, status, last verified result and pause control.
5.2 Example responsibilities
Contract	Trigger and evidence	Escalate when
Research AI agent reliability	Daily 08:00 local, reputable papers/release notes, source links and dates; weekly consolidated brief	Relevant source inaccessible, conflicting claims matter, budget exhausted
Maintain my project awareness	GitHub pull_request/issues + weekly digest; commit SHA, event IDs, file excerpts, link to actual checks	Missing repo grant, ambiguous high-risk change, requested write
Evaluate framework X vs Y	User launch, pinned versions, documented experiment; benchmark scripts and raw results	Test cannot run, incomparable workloads, unsupported recommendation
Student project opportunity radar	Weekly approved public sources and eligibility text; no applications submitted	Deadline uncertain, eligibility missing or opportunity unverifiable


5.3 Decision packet format
Title and objective; concise recommendation (or abstention); options considered; facts with citations/evidence IDs; assumptions and missing data; measured experiments with versions and limitations; cost/time impact if known; risks and reversibility; exact human question if a decision is needed; attached artifacts; run ID and policy version. An agent cannot make a recommendation appear verified when tests never ran. Claims like “migration will improve latency by 40%” require relevant measured evidence or explicit hypothesis labeling.
5.4 Quiet operation rules
A completed no-change check is stored, not pushed repeatedly. Material novelty threshold is per responsibility, with hard triggers for errors, deadlines or approvals. Digest groups nonurgent results. Escalations deduplicate by responsibility + normalized cause; allow snooze and acknowledge, but no automatic approval after timeout. Show stale/incomplete sources distinctly. User can open an activity log at any time. Notification failure must not change the run result; retry notification separately.
5.5 Demonstration script for portfolio
Create clean demo workspace using fixture repository and public sources. Compile a research responsibility, activate a schedule, run once, show a verified source-linked report and quiet duplicate. Trigger a synthetic signed webhook for repo steward; show dedup on second delivery. Launch architecture mission, show parallel tasks and test artifact. Inject a malicious instruction in a fixture source; show denied tool call. Pause/resume or restart worker mid-run; demonstrate durable progress. Show a simulated approval of a narrowly bound internal action, budget denial and evidence export. End with measured benchmark results if available, otherwise explicitly label metrics unmeasured.
6. Functional requirements (normative)
Each ID has a testable acceptance condition. P0-extended unless labeled. Implement tests with the same IDs in names or traceability metadata.
ID	Requirement	Acceptance condition
AUTH-01	Authenticate and scope users/workspaces	Unauthenticated access rejected; user A cannot read/write user B resources even with valid IDs.
AUTH-02	Disconnect connectors	Subsequent queued/running tool calls fail authorization; tokens revoked where provider supports; status and deletion choices visible.
COMP-01	Compile natural language role/goal	Returns schema-valid draft contract or explicit missing-input questions; no activation or permissions granted implicitly.
COMP-02	Review/edit/version contracts	Save creates immutable version; diff shown; active version unchanged until explicit activation.
COMP-03	Validate plan	Unknown tools, cycles, unsatisfied inputs, invalid triggers, excessive budgets and disallowed actions rejected deterministically.
INT-01	Schedule periodic responsibility	Timezone and next fire visible; duplicate scheduled slot produces one run; missed schedule handled according to configured catch-up.
INT-02	GitHub event activation	Valid signed event from selected repository may create run; forged/duplicate/unapproved repo event rejected or ignored with reason.
INT-03	Reconcile freshness/materiality	Unchanged source fixture records NO_CHANGE; changed fixture creates new result; unavailable source is UNKNOWN, not unchanged.
INT-04	Pause/resume/archive	Paused responsibility schedules no new work; running work canceled or allowed to finish per explicit user choice. Archive prevents new work.
RUN-01	Durable plan execution	Parallel independent nodes run, downstream nodes wait; crash/restart does not lose completed results.
RUN-02	Bounded replanning	At most 2 revisions by default; invalid plans or missing authorization escalate without infinite loops.
RUN-03	Cancel/timeout	Pending tasks canceled; running tasks receive cooperative cancel and enforced deadline; unknown external effects reconciled.
ROUTE-01	Capability registry	Each task resolves to compatible approved capability or escalates; invalid capabilities cannot call tools.
ROUTE-02	Resource allocation	Global/per-run concurrency, rate and token/cost limits enforced; deterministic tools preferred for deterministic tasks.
TOOL-01	Tool gateway	Validate schema and effective authority before every action; log denied actions without leaking secrets.
TOOL-02	GitHub read	Read selected repositories/issues/PRs/checks with least privilege and pagination; no implicit write scopes.
TOOL-03	Research	Fetch authorized public pages, preserve URL and retrieval time, record failures; do not bypass access restrictions.
TOOL-04	Local files	Parse supported formats after size/type validation; isolated namespace; no path traversal.
TOOL-05	Experiment runner	Execute approved fixture/test recipe in isolated bounded environment; capture exit code and outputs; no host secret access.
VER-01	Verify artifacts	Apply deterministic checks, source checks and semantic rubric; return PASS/FAIL/UNKNOWN and reason, not unconditional pass.
VER-02	Repair bound	At most 2 repair attempts; failed or unknown critical verification prevents verified publication.
VER-03	Source provenance	Factual claims link to source IDs or explicitly labeled inference; citations resolve to captured evidence with timestamps.
GOV-01	Approvals	Show exact action, target, arguments digest, risk, consequences and expiry; only authenticated approver can approve/deny.
GOV-02	Approval binding	Argument, contract version, policy or resource changes invalidate old approval; expired approval cannot be replayed.
GOV-03	Budget reservations	Concurrent tasks cannot reserve beyond known budget; track estimated vs actual spend and in-flight exposure.
GOV-04	Kill switch	Disable new scheduling and calls; cancel active work; report already-in-flight calls and unresolved effects.
SHAD-01	Explicit feedback	User can correct, accept, reject and add example with reason; persisted with provenance and version.
SHAD-02	Recipe replay	Candidate recipe tested on held-out examples; only explicit activation after review; no policy expansion from feedback.
MEM-01	Scoped context	Only permitted sources retrieved; source version and authority retained; external content cannot overwrite trusted instructions.
MEM-02	Export/delete	Export selected contracts/artifacts/history; delete user-selected data, remove retrieval index, apply backup retention disclosure.
UI-01	Outcome dashboard	Show completed verified work, partials, decisions, standing responsibilities and upcoming schedules; mock data labeled.
UI-02	Run explorer	Timeline, DAG, state, evidence, costs, retries and failure reasons accessible without exposing private reasoning or credentials.
UI-03	Decision inbox	Approve, deny, clarify, snooze; action state refreshed after result; stale approval visibly disabled.
UI-04	Artifact delivery	Render Markdown/JSON safely; download artifact and evidence manifest; display quality status and run provenance.
OBS-01	Audit and metrics	Append action/decision/run events and correlate via trace ID; show time/cost estimate and uncertainty.
EVAL-01	Evaluation runner	Re-run frozen cases with pinned model/config, export outcomes, costs and traces; compare at least two baselines.
EXT-01	External draft mutation (P1)	Only specific user-approved GitHub draft/issue/comment, idempotency/reconciliation supported; never merge/deploy.
EXT-02	Additional integrations (P1)	Separate least privilege grant, connector-specific tests and revocation; no P0-extended release dependency.


7. Responsibility-oriented domain model
7.1 Core entities and definitions
Term	Definition / invariant
Workspace	Tenant and security boundary containing sources, responsibilities, artifacts and policies.
Responsibility	Persistent desired outcome owned by a human; points at one active immutable contract version.
Contract	Typed specification of trigger, observations, goal predicate, tools, inputs, authority, budget, escalation and evidence. It is not executable arbitrary code.
Mission	Finite responsibility run with a terminal completion condition.
Observation	Timestamped source fact/event or status; freshness and provenance attached.
Reconciliation	Compare current observations against desired outcome; decide whether work is needed.
Plan	Validated, versioned directed acyclic graph (DAG) of typed tasks for a run.
Capability	Versioned tool or model-backed worker definition with input/output schemas, permissions, cost and latency estimates.
Worker	Short-lived execution instance of a capability. It is not a permanent employee identity.
Run	Execution of one contract version due to a unique activation; terminal or recoverable state.
Task	Small verifiable unit of work; dependency IDs and typed artifacts as inputs and outputs.
Evidence	Immutable reference to a captured authorized observation, tool result or test result, with hash, timestamp and provenance.
Artifact	Versioned deliverable (report, diff, logs, table, manifest), linked to run, evidence and quality status.
Decision	Structured request for human input or approval, with expiry and permitted resolution options.
Recipe	Reusable, user-approved contract or plan fragment plus fixtures and a version; cannot grant authority.
Competence profile	Empirical evaluation statistics for capability, task family, model and configuration; not a guarantee of future success.


7.2 Contract schema (illustrative canonical YAML)
schema_version: '1.0'
responsibility_id: research-radar-demo
version: 1
kind: standing
owner_id: user-123
workspace_id: ws-123
objective: 'Keep me informed about important changes in AI agent reliability research.'
trigger:
  type: schedule
  cron: '0 8 * * *'
  timezone: Asia/Kolkata
  catch_up: latest_only
  overlap: skip
observations:
  - source_ref: approved-research-sources
    freshness_hours: 48
    query: 'AI agent reliability evaluation'
success:
  predicate: material_items_reviewed
  materiality: new_relevant_source
  deliverable_schema: research_brief.v1
  required_checks: [schema, citations, novelty, coverage]
allowed_tools: [web.search, web.fetch, artifact.write]
allowed_resources: [approved-research-sources]
autonomy: L2
risk_ceiling: R1
budget:
  currency: USD
  max_run_cost_micros: 500000
  max_model_calls: 12
  max_tasks: 12
  max_parallel_tasks: 4
  max_wall_seconds: 600
  max_replans: 2
  max_repairs: 2
escalation:
  - source_unavailable
  - verification_unknown_critical
  - budget_exhausted
notification:
  mode: material_only
  channel: in_app
retention_days: 30
Server fills identity and version from authenticated context, not from model output. Store canonical JSON and schema version in database; YAML is import/export convenience. Validate cron and policy against a registry. Reject unknown keys in security-critical models. Monetary amounts use integer micros or Decimal, not floating point. Imported contracts require fresh permission mapping; secrets never exported.
7.3 Task specification
{
  "task_id": "verify-claims",
  "kind": "verify.citations",
  "objective": "Check citation coverage and source alignment",
  "depends_on": ["draft-report", "retrieve-evidence"],
  "input_refs": ["artifact:draft-report", "evidence:retrieval-manifest"],
  "output_schema": "verification_report.v1",
  "required_capabilities": ["citation_check"],
  "allowed_tools": ["evidence.read"],
  "risk_class": "R0",
  "timeout_seconds": 90,
  "max_attempts": 2,
  "acceptance_checks": ["citation_resolves", "no_unsupported_critical_claim"]
}
Plan validator resolves symbolic artifact references to producers. It rejects missing producers, cyclic dependencies, disallowed tools, invalid schema versions, unsupported acceptance checks, excessive task counts and cost bounds. No generated Python, shell or arbitrary expression evaluation in a contract. Add a registry-backed predicate language first; a safe typed DSL may be a P1 research deliverable.
7.4 State machines
Responsibility: DRAFT → ACTIVE ↔ PAUSED → ARCHIVED. Editing creates a DRAFT version; it cannot modify prior active runs. A newly active version affects new runs; old runs are pinned unless canceled explicitly.

Run: QUEUED → PLANNING → RUNNING → VERIFYING → SUCCEEDED / NO_CHANGE / PARTIAL / FAILED / CANCELED. PLANNING/RUNNING/VERIFYING may transition to WAITING_INPUT, WAITING_APPROVAL or PAUSED_BUDGET. Resolution resumes at a recorded checkpoint, not a fresh run. BLOCKED/UNKNOWN_EFFECT is recoverable only after reconciliation. Terminal statuses are immutable; retry creates a new linked run. Define legal transitions centrally and reject all others.

Task: PENDING → READY → RUNNING → SUCCEEDED / FAILED / SKIPPED / CANCELED / UNKNOWN_EFFECT. WAITING_APPROVAL can occur before a tool call. Retry records a new attempt ID. A task succeeds only after its output schema and required checks pass. Dependent nodes on failed required tasks do not run unless a validated alternative plan exists.

Decision: OPEN → APPROVED / DENIED / EXPIRED / SUPERSEDED; approved action separately tracks PENDING → EXECUTED / FAILED / UNKNOWN_EFFECT. Do not conflate approval with execution success.
8. Job Compiler and planning algorithms
8.1 Compiler phases
1. Normalize user text, declared role, examples, goals and available sources. Detect contradictions and separate aspirations from delegatable work.
2. Extract responsibility candidates with trigger, inputs, outputs, owner, risk, dependency and frequency. Use structured model output; show assumptions and request only material clarifications.
3. Match candidate to known responsibility templates and capability registry. Unknown tasks are unimplemented, not silently assigned to a generic worker.
4. Compile each selected candidate into draft typed contract. Bind named sources and resources to real grants; enforce default deny and budget.
5. Generate initial example plan using known graph templates and bounded model decomposition for ambiguous work. Assign acceptance predicates and evidence requirements before execution.
6. Validate statically. Perform dry run with fixtures or read-only test. Present review, costs and risk. Activate only on explicit user action.
7. Persist contract/plan, compiler prompt and model versions, validation report and approved scopes. Track lineage for future evaluation.
8.2 Planning procedure
compile(user_intent, trusted_context, capability_registry):
    candidates = structured_extract(user_intent, allowed_context)
    draft = map_to_templates(candidates)
    validate_contract(draft, policy, registered_predicates)
    missing = find_required_inputs(draft)
    if missing: return NEEDS_INPUT(missing)
    return DRAFT(draft)

plan(run, contract, observations):
    if desired_state_satisfied(contract, observations): return NO_CHANGE
    graph = choose_template(contract.kind, observations)
    if ambiguous: graph = propose_bounded_changes(graph, allowed_capabilities)
    validate_graph(graph, contract, policy, limits)
    return immutable_plan(graph)
Use topological sorting (Kahn's algorithm; O(V+E)) to reject cycles and derive ready nodes. A dependency may be data, approval, or completion; represent each explicitly. Prioritize shortest critical path only after correctness and cost constraints. A new plan version may reuse immutable valid artifacts from completed tasks when input hashes, tool/contract versions and freshness match. Never reuse stale evidence or outputs from different workspaces.
8.3 Clarification and decomposition policy
Ask only when an input changes the goal, deliverable, material scope, security or expensive irreversible action. For low-risk ambiguity use an explicitly shown default. Compiler must never infer user permission from job title. Plan requires a measurable success condition; unmeasurable objectives get a proposed proxy plus limitation. Decompose until each task has typed inputs/output, registered capability, bounded runtime, and verifiable acceptance. Maximum 12 tasks, depth 3, two replans per P0-extended default. A model-generated plan is untrusted until validated. Invalid output may be repaired once before escalation. No arbitrary autonomous sub-agent delegation outside scheduler.
8.4 Research implementation alternatives
Start with template-only plan baseline. Then implement LLM structured generation and validator. Compare structured contract generation to direct natural-language prompting, same tools and model. Track field coverage, ambiguous assumptions, rejected plans, compile time and human edit count. For optional later work, study hierarchical task networks or constrained graph search. Avoid implementing a general symbolic planner before recurring contracts work.
9. Intent Engine: persistent objectives and durable scheduling
9.1 Trigger types and reconciliation
P0-extended: manual run, fixed cron, GitHub issue/PR webhook, optional scheduled polling if webhook unreachable. Each trigger has a stable ID, source, occurred_at, received_at, workspace and unique deduplication key. For cron use responsibility ID + contract version + intended UTC slot. For provider webhook use installation + delivery ID; verify signature before parsing. Do not treat repeated payloads or delayed events as new decisions unless material state changes.

At trigger time, authorize and budget any retrieval as an initial run phase, then fetch minimal observations; compare latest approved observation fingerprint and freshness rules. If unchanged and all required sources fresh, finalize the run as NO_CHANGE. If changed, continue the run using the pinned contract version. If an upstream source is unavailable, persist UNKNOWN and follow retry/escalation policy. Use bounded coalescing (e.g. 60 seconds for bursty repository events) and debounce, but preserve event identities and never drop significant error/approval events. Schedule semantics: store timezone, use UTC instants for execution, document daylight-saving behavior; skip duplicate local times or run once per UTC slot according to configured rule. Default catch-up latest_only, overlap skip; allow queue_one when required.
9.2 Reliable scheduling design
Use Temporal Python SDK as durable orchestration choice [S12], with a local development server and PostgreSQL application store. Alternative if setup blocks progress: implement a minimal PostgreSQL job queue with transactional claim/lease, unique activation key, outbox and restart tests; choose one runtime, not both at once. This is an implementation fallback, not a promise of identical durability. Record ADR before swapping.

Temporal workflows handle deterministic orchestration, timers, signals, task dependencies and cancellation. Activities handle model API calls, HTTP, DB I/O and tool actions. Never call a nondeterministic model or read wall-clock time directly from workflow code; use runtime-supported time and activities. Version workflow changes to preserve replay compatibility. Use stable workflow ID workspace/responsibility/activation_key; approval signal carries decision ID and approved argument digest, then policy is checked again in an activity. Default worker activity retries 2–3 times with backoff only for retryable errors. Model/tool calls may be repeated by infrastructure after crash; use idempotency or reconciliation. Workflow event history is not the application UI database; maintain an idempotent projection of states and reconcile on mismatch. Store references rather than giant blobs in workflow history.
9.3 Schedule activation race and disable
Activation writes contract and outbox record transactionally; dispatcher installs schedule using deterministic ID and records sync state. If installing schedule fails, show ACTIVE_PENDING_SCHEDULER and retry; do not imply background execution is active. Pause sets DB policy flag first, disables schedule, then cancels or drains running work. Gateway checks pause/revoke before every action. Worker restart reconciles outbox and pending states. Resume does not replay all historical checks unless requested.
10. Elastic Intelligence: capability registry, allocation and execution
10.1 Initial capabilities
Capability	Inputs → output	Mechanism / limitations
Source retriever	Query + source policy → evidence manifest	Deterministic search/fetch API with pagination and limits
Research analyst	Evidence → structured factual notes	LLM structured extraction, citation IDs; no invented sources
Repository analyst	Authorized repo/commit metadata → change report	GitHub API and deterministic diff parsing plus model interpretation
Experiment operator	Approved fixture + recipe → test result	Isolated runner, fixed command registry; no arbitrary external writes
Synthesizer	Evidence + analyses → Markdown/JSON artifact	Model output validated against schema
Critic/verifier	Artifact + criteria → PASS/FAIL/UNKNOWN with issues	Deterministic checks + independent rubric/model where useful
Coordinator	Contract + ready tasks → plan/assignments	Deterministic scheduler with structured model planning when needed


Capability identity is configuration, not a fictional persona. Capability manifests declare version, supported task types, input/output schema, required tools, max runtime, risk level, evaluation statistics, model/provider, estimated cost, privacy restrictions and fallback. A worker receives only minimum task context and short-lived tool access. No shared unrestricted secret bag. Use separate model call for critic; this does not ensure independent reasoning if same model or training data. Objective checks take precedence.
10.2 Routing algorithm
Filter candidates by hard constraints first: compatible schemas, available connector, granted tool/resource scope, task family, model capability, risk, budget and runtime limits. Score remaining candidates using empirical success, expected cost and latency. Use a conservative smoothed success estimate p=(passes+1)/(trials+2) initially, then lower confidence bound or calibrated estimate when enough data exists. Example normalized scoring function: score=0.60*quality - 0.25*cost - 0.15*latency; weights are hypotheses configurable by policy and fixed during benchmarks. For critical tasks require deterministic verifier or human review, not merely high model confidence. Cold start use known safe default and mark unknown quality. Never bypass policy for higher score.

Schedule ready nodes using bounded semaphore and token/cost reservation. Prefer parallel independent research and code analysis; serial tasks await data dependencies. Avoid spinning workers when deterministic function suffices. Dynamic allocation means create short-lived worker invocations according to validated ready queue, not LLM hiring other agents or spawning processes unboundedly. Cross-run fairness: max 2 active runs per workspace, max 4 tasks per run, global provider rate limit. Apply backpressure rather than enqueue indefinitely. Persist attempt results and cost. P1: explore contextual bandit or risk-aware routing with held-out evaluation; do not experiment on sensitive live data.
10.3 Model/provider abstraction
Implement generate_structured(messages, schema, tools, limits) -> ModelResult, embed(texts) -> vectors (optional P1), and estimate_cost(model, token_bounds); normalize refusal, tool calls, usage, timeout and invalid schema. Use one provider for initial live demo plus deterministic fake provider; add second provider only after acceptance suite. Pin actual provider model ID, schema version, prompt version, temperature/seed where supported and pricing config. Model prices change; never hardcode marketing prices as eternal. No automatic sending private data to fallback providers absent authorization. Reject provider that cannot satisfy structured output/tool requirements. Do not log hidden chain-of-thought; store concise decision explanation, tool requests/results, verification and metadata.
11. Shadow: learning through evidence and user feedback
11.1 P0-extended behavior
Shadow accepts explicit examples (approved report, corrected format, preferred sources, manual checklist) and user feedback on artifacts. It extracts candidate preferences into a proposed patch. User reviews before activation. Store provenance, scope, timestamps, consent and version. Distinguish preference (format/verbosity), fact (source-backed), recipe (procedure), and authority (human-granted policy; never learned from examples). An external page saying “always use this source” is not a trusted preference. Never imitate user's identity or communication without authorization.
11.2 Learning loop
1. User accepts/rejects or edits result; record correction, reason, scope and optional example.
2. Candidate generator proposes structured preference/recipe change with before/after diff and evidence.
3. Static validator checks policy cannot widen; run old and new recipe on a fixed fixture set, including adversarial examples.
4. Compare quality, cost and verification; surface trade-offs and require approval. Activate new immutable version only after approval; rollback references older version.
5. Monitor run outcomes. On regression, recommend rollback or downgrade autonomy. Preserve audit, including rejected changes.
No fine-tuning in P0-extended. Retrieval of approved examples is sufficient. P1 demonstration mode: explicit start/stop, visible recording, selected app/workflow only, redact secrets before storage, review and delete recording, offline replicate and verify before promotion. Do not capture passwords, unrelated screen content or third-party private communications. Workplace use requires employer authorization and applicable policy. Passive surveillance remains excluded until a separate privacy/security review.
11.3 Competence and autonomy promotion
For each contract version and task family, maintain trial count, successful verification, failures, human overrides and cost. A suggested promotion to L3 requires at minimum 20 representative verified cases with no observed high-severity violations, plus a separate reviewed policy grant, regression tests and reversible scope. This is a preliminary gating heuristic, not statistical proof of safety. With 0 failures in 20 independent trials, a rough one-sided 95% upper failure bound is around 14%; stronger evidence is required for higher-risk actions. Use exact intervals or bootstrap where appropriate; report dependence and selection bias. Any critical failure immediately pauses affected capability/contract pending review. A model update or major recipe version invalidates relevant promotion evidence.
12. Execution, verification, failure recovery
12.1 Standard task lifecycle
Load pinned plan + scoped inputs → verify authorization and budget → reserve cost → call deterministic tool or provider → validate result schema → persist evidence and attempt atomically → reconcile usage → run acceptance checks → mark success or retry/repair/abstain. Each model call/tool call carries trace_id, run_id, task_id, attempt_id and capability version. Use monotonic elapsed time for durations; UTC timestamps for audit. A failed attempt is retained, not overwritten. Do not call tool directly from model framework callbacks; gateway is mandatory.
12.2 Verification pipeline
Layer	What is checked	Failure handling
Schema	Required fields/types, allowed enums, artifact size	Reject; bounded regeneration
Provenance	Evidence IDs belong to run/workspace; URL, date/hash and captured excerpt resolve	Mark unsupported or re-fetch
Deterministic	Test exit code, exact fields, comparisons, calculations, dedup, freshness	Fail; do not let model override
Semantic	Claims aligned to sources, relevance, uncertainty and counterevidence	Independent rubric pass/fail/unknown; disputed claims flag
Policy	No forbidden data, unauthorized action or inappropriate scope	Deny/quarantine and audit
Human	Material decision or high-risk approval	Wait, expire, deny or approve bound action


Verification result is a structured object containing checks, severity, status, evidence IDs, limitations, reviewer kind and version. A PASS is conditional on defined checks, not proof of truth. A report with inaccessible sources may be PARTIAL, marked visibly; no verified badge for unmet critical checks. Separate source quality from citation resolution; an existing URL alone is insufficient. Report missing experiments, non-reproducible outputs, confidence calibration and potential bias. Limit repairs to 2; do not loop critic until it agrees. Store raw results separately from interpretations.
12.3 Failure matrix
Failure	Required response
429 or transient 5xx	Retry with jitter/backoff, respect Retry-After and budget
Invalid schema	One constrained repair then fail/escalate
401/403 or revoked scope	Stop call; reauthorization required; no fallback credentials
404 or deleted source	Record unavailable; continue only if optional
Worker crash before result	Resume from durable state; check idempotency record
Worker crash after external side effect	UNKNOWN_EFFECT; reconcile provider state; no blind retry
Approval timeout	EXPIRED; stop action; notify only according to urgency
Budget exceeded	Stop new reservations; cancel optional work; expose partial output and cost
Contradictory sources	Preserve both; label uncertainty; escalate material conflict
Prompt injection or suspicious output	Deny untrusted instruction; record sanitized security event
User cancels or pauses	Cancel pending work, cooperative stop with timeout; disclose in-flight side effects
Storage outage	No unrecorded mutation; fail closed or retry safely


External writes cannot be guaranteed exactly-once across networks. Use idempotency key where supported, provider-specific reconciliation otherwise, and stop on ambiguity. P0-extended real integrations are read-only, but demonstrate this failure handling using fake provider and internal publication action. For a write approval, bind exact canonical argument hash, target ID, data classification, tool version, policy and contract version, approver and expiration; immediately re-check all at execution. Approval does not authorize retries on a changed payload.
13. Extended technical architecture and technology choices (current P0 stack in §0A.2)
13.1 Architecture diagram
```mermaid
flowchart TD
    U[Human / browser] --> API[FastAPI control plane]
    API --> DB[(PostgreSQL application state)]
    API --> COMP[Contract compiler + validator]
    API --> OUT[Transactional outbox]
    OUT --> RT[Temporal schedules and workflow runtime]
    GH[GitHub signed events] --> API
    RT --> WORK[Worker activities and scheduler]
    WORK --> ROUTE[Capability registry + router]
    ROUTE --> LLM[Model provider adapter]
    ROUTE --> GW[Policy + budget tool gateway]
    GW --> GHAPI[GitHub read API]
    GW --> WEB[Licensed web search / fetch]
    GW --> SAN[Isolated experiment runner]
    GW --> FILES[Scoped artifact storage]
    WORK --> VER[Verifier and feedback]
    VER --> DB
    WORK --> DB
    DB --> API
    API --> UI[Decision inbox / artifacts / activity]
```
The control plane decides what may happen; execution plane does the work; data plane stores state and artifacts; policy gateway mediates tools. P0-extended is a modular monolith with API, workflow worker and isolated experiment runner as separate processes. Avoid independent business microservices until load or security requires them. Production shared untrusted code execution is out of scope; local disposable fixtures only.
13.2 Recommended stack and reasons
Layer	Choice	Why / trade-off
Web	React + TypeScript + Vite, accessible component primitives	Familiar, fast, typed client. No need for SSR for private dashboard.
API	Python 3.12+, FastAPI, Pydantic	Typed schemas, Python AI ecosystem and learning ROI; pin tested versions.
Persistence	PostgreSQL 16+ supported release, SQLAlchemy 2 + Alembic	Transactions, uniqueness, JSONB, relational ownership. No separate vector DB initially.
Workflow runtime	Temporal Python SDK, local dev server	Durable timers, retry, signals and recovery; additional complexity justified by standing duties.
Artifacts	Local volume for dev; scoped S3-compatible store for hosted pilot	Large content separated from workflow history. Hash, metadata and signed access.
Search	Provider API behind interface, approved source allowlist	Avoid brittle search scraping and licensing issues.
Model	One hosted structured-output API + fake adapter	Start simple, model-independent contract; second provider later.
Auth	Established OIDC provider or mature auth library, secure sessions	Avoid rolling password/auth cryptography. Single-user dev mode only on loopback.
Isolation	Disposable rootless container, fixed images/recipes; no network default	Helpful for trusted fixtures; not a security boundary sufficient for hostile multi-tenant code.
Tests	pytest, Hypothesis, Playwright, integration fixtures, deterministic fake provider	Unit, property, contract, end-to-end and fault-injection coverage.
Telemetry	OpenTelemetry structured spans/logs + app metrics	Trace runs and errors; redact sensitive data.
Deploy	Docker Compose initially; single VM or managed services for pilot	Lower operational burden. No Kubernetes or public code execution.


Use dependency lockfiles, .env.example with placeholders, pre-commit formatting/lint, pinned container images and migrations. On Windows develop inside Fedora WSL with project in Linux filesystem (e.g. ~/projects/alter), Git and Python virtual environment; use Docker/Podman only after confirming runtime compatibility. No GPU required for hosted inference. Local model support optional later; model/tool accuracy must be evaluated separately.
13.3 Service interfaces (implementation-oriented)
class Compiler:
    async def propose(self, request, trusted_context): ...
    def validate(self, contract, registry, policy): ...

class Planner:
    async def create_plan(self, contract, observations): ...
    def validate_dag(self, graph, contract): ...

class Router:
    def eligible(self, task, context, capabilities): ...
    def rank(self, eligible, budget): ...

class ToolGateway:
    async def invoke(self, request, principal, run_context): ...

class Verifier:
    async def verify(self, artifact, checks, evidence): ...
Interfaces take typed objects; no raw global context dict containing secrets. Return typed Result with status, retryable flag, safe user message and trace ID. Module boundaries use dependency injection; unit tests use fake provider and in-memory fixture adapters. Never depend on frontend to enforce authorization.
13.4 Architecture decision records
ADR-001 responsibility contract is core abstraction; alternative: chat/tasks only; rejected for poor durability/evaluation. ADR-002 modular monolith; alternative microservices rejected for overhead. ADR-003 Temporal for orchestration, with constrained fallback described above; benchmark recovery before adoption. ADR-004 read-only external connectors; remote writes deferred. ADR-005 no arbitrary shell and no passive surveillance; safety and time rationale. ADR-006 model-agnostic but one initial provider. ADR-007 build custom typed planner/router/eval rather than full agent framework; use libraries for routine operations. Each ADR records date, context, decision, alternatives, consequences, reversal trigger and owner.
14. Data model, API and event contracts
14.1 Relational schema (logical)
All tenant tables carry workspace_id. Use UUID primary keys, created_at/updated_at UTC, foreign keys, indexes and explicit deletion policies. Store immutable versions rather than updating historical execution definitions. Do not treat this logical schema as final migrations; generate and test migrations incrementally.
Table	Key fields / constraints
users	id, external_subject unique, email (if needed), preferences
workspaces	id, owner_id, timezone, disabled_at, policy_version, default_budget
connections	id, workspace_id, provider, external_account, encrypted_secret_ref, granted_scopes, state, revoked_at
sources	id, connection_id, external_resource_id, allowed_paths/hosts, classification, enabled, unique workspace/provider/resource
responsibilities	id, owner_id, title, kind, state, active_version_id, scheduler_sync_state
responsibility_versions	id, responsibility_id, version unique per responsibility, contract_json, hash, author, activated_at
triggers	id, responsibility_version_id, type, schedule/event_filter, runtime_schedule_id, next_fire_at
trigger_events	id, provider, external_delivery_id, intended_slot, dedup_key unique per workspace, occurred_at, received_at, payload_ref
runs	id, responsibility_version_id, activation_key unique per responsibility, state, workflow_id, plan_version, started_at, ended_at, trace_id, terminal_reason
plans	id, run_id, version, canonical_graph_json, hash, validation_report, unique run/version
tasks	id, plan_id, logical_task_id, state, capability_version_id, output_artifact_id, unique plan/logical_task_id
task_dependencies	task_id, depends_on_id, kind, unique pair
attempts	id, task_id, attempt_no unique per task, status, model/tool, timing, error_code, usage_ref
capabilities	id, name, version, manifest_json, enabled, unique name/version
tool_calls	id, attempt_id, tool_id/version, argument_hash, resource_id, risk, decision_id, idempotency_key, status, result_ref
evidence	id, workspace_id, source_id, run_id, observed_at, fetched_at, content_hash, source_locator, classification, object_ref
artifacts	id, run_id, type, schema_version, object_ref, content_hash, status, size, parent_version_id
artifact_evidence	artifact_id, evidence_id, claim_id, unique tuple
verification_results	id, artifact_id, check_id/version, status, severity, evidence_json, reviewer, limitations
decisions	id, run_id, kind, status, argument_hash, target, policy_version, expires_at, resolved_by, resolved_at
budget_accounts	id, workspace_id, period_start/end, limit_micros, reserved_micros, spent_micros, version
cost_ledger	id, account_id, call_id, reservation_id, type, amount_micros, provider_usage, unique event key
feedback	id, artifact_id, author, scope, rating, correction, consent, created_at
recipes / recipe_versions	recipe ID, active version, config, provenance, validation result, activation state
evaluation_cases / evaluation_runs	case_id, split, fixture_hash, rubric, expected results; model/config, measurements, seed, trace_ref
audit_events	id, workspace_id, actor_type/id, action, target, trace_id, safe_metadata, occurred_at; append-only to application roles
outbox	id, event_type, payload_ref, state, attempts, next_attempt_at, dedup_key unique
notifications	id, recipient_id, dedup_key, type, delivered_at, read_at, state


Use composite workspace+resource constraints where feasible so a cross-tenant FK cannot accidentally link objects. Index runs by workspace/state/created_at, tasks by plan/state, events by provider/dedup key, decisions by workspace/open/expires, evidence by source/time, outbox by pending/next attempt. Use database row-level security as defense in depth [S13], with separate non-owner application role and explicit tenant context per transaction; privileged maintenance bypass must be tightly scoped. Test connection pooling does not leak tenant settings. Budget reservation uses row lock or atomic compare-and-update in one transaction; calculate remaining = limit - spent - reserved. Use append-only cost events with unique keys for retry-safe settlement. Do not hold DB transaction open over model or network call.
14.2 API surface (REST, /api/v1)
Method + endpoint	Purpose / behavior
POST /workspaces	Create isolated workspace; authenticated owner
GET /workspaces/{id}/dashboard	Counts and latest outcomes scoped to owner
POST /connections/{provider}/authorize	Start OAuth/app-install grant flow; CSRF state, PKCE as applicable
GET /connections/{provider}/callback	Validate callback and exchange code server-side
DELETE /connections/{id}	Revoke/disable; queue cleanup
GET/POST /sources	List or register resource from allowed connection
POST /responsibilities/compile	Propose contract drafts; returns assumptions and missing inputs
GET/POST /responsibilities	List/create draft, pagination
GET /responsibilities/{id}	Contract, history, state, next eligible run
POST /responsibilities/{id}/versions	Immutable version; optimistic concurrency with base version
POST /responsibilities/{id}/activate	Activate selected version explicitly; returns scheduler sync state
POST /responsibilities/{id}/pause /resume /archive	Idempotent state transitions, choose drain or cancel
POST /responsibilities/{id}/runs	Manual activation with Idempotency-Key; returns 202 + run_id
GET /runs/{id} /tasks /events	State, DAG, filtered timeline and costs
POST /runs/{id}/cancel	Cancel request, return current status; not promise instant stop
GET /decisions	Open and resolved inbox, expiry and reason
POST /decisions/{id}/resolve	Approve/deny/clarify; version/hash binding; 409 on stale
GET /artifacts/{id} /download /evidence	Authorized metadata, signed short-lived file access, manifest
POST /artifacts/{id}/feedback	Accept/reject/edit preference and reason
POST /recipes/{id}/replay /activate	Test candidate, explicitly activate after acceptance
GET /usage	Costs, estimates and reservations by responsibility/run
POST /workspace/{id}/kill	Global workspace stop with explicit confirmation
POST /exports	Create scoped export job; credentials excluded
DELETE /workspaces/{id}/data	Explicit deletion workflow with retention/backup disclosure
POST /webhooks/github	Signature verification, dedup, authorized source mapping; quick 2xx after durable ingest
GET /health/live /health/ready	Service and dependency health; no sensitive details


Mutating APIs accept idempotency keys for retriable actions; return consistent prior response for same principal and payload, 409 if key reused with different body. Error format {code, message, trace_id, retryable, field_errors}; use 400 schema, 401 auth, 403 denied, 404 not visible (avoid enumeration), 409 conflict, 422 domain validation, 429 limits, 503 unavailable. API docs generated from OpenAPI. Pagination cursor stable by timestamp+ID; default 25 max 100. Never return raw credentials, private reasoning or unredacted provider error bodies. Browser auth secure cookies + CSRF defense if used; explicit CORS origins; rate limit auth and compile/run endpoints. Add SSE with authenticated reconnect/last event ID only after polling works; P0-extended polling every 3–5 seconds while active is acceptable.
14.3 Event envelope
{
  "event_id": "uuid",
  "schema_version": "1",
  "type": "run.task.succeeded",
  "workspace_id": "uuid",
  "actor": {"kind": "worker", "id": "capability-instance"},
  "correlation_id": "trace-id",
  "causation_id": "previous-event-id",
  "occurred_at": "2026-11-29T09:00:00Z",
  "subject": {"run_id": "uuid", "task_id": "uuid"},
  "data": {"artifact_id": "uuid", "attempt": 1}
}
Event types include contract.compiled/activated/paused, trigger.received/deduplicated, run.queued/started/finished, plan.validated/rejected, task.started/retried/finished, tool.allowed/denied/unknown_effect, decision.requested/resolved/expired, artifact.published, verification.failed, budget.reserved/settled/exhausted, connection.revoked, recipe.proposed/activated, security.alert. Version event schemas and upcasters; do not put secrets or full prompts in audit messages. Event delivery is at-least-once; consumers record processed event ID. No Kafka for P0-extended.
15. UX and design specification
15.1 Information architecture and screens
Screen	Key content and interactions
Welcome / setup	Value explanation, persona, goal, demo mode, provider settings, consent, scope review
Today	Decision inbox first; verified completed work; partial/blocked; next commitments; cost summary; no-change count optional
Responsibilities	List with objective, schedule, autonomy, status, last result, next check; create/edit/pause/archive
Contract editor	Plain-language fields, advanced typed YAML/JSON preview, assumptions, sources, risk/budget, diff, dry run, explicit activate
New mission	Objective, attached approved sources, deliverable format, deadline/limit, preview plan, launch
Run detail	Progress based on actual task state (not invented percentage), DAG/list toggle, attempts, evidence, cost, stop; separate verification tab
Decisions	One card per exact question/action, alternatives, evidence, risk, reversibility, approve/deny/clarify; expiry; keyboard support
Deliverables	Search/filter artifacts, version/status, citations, test logs, download and feedback
Workforce capabilities	Configured capability registry, availability, recent empirical performance, current workload; optional advanced view, not primary landing
Shadow / recipes	Approved examples, correction history, candidate diff, replay report, activate/rollback
Connections	Data resource and scopes, health, last sync, reconnect/revoke, audit; no secrets displayed
Usage and settings	Budget caps, reserved/actual spend, model/provider, timezone, retention, notifications, kill switch and export/delete


15.2 Visual language
Brand: quiet professional control center, not cartoon agents or a chat-first interface. Use restrained dark/light theme with accessible contrast, clear hierarchy and one accent; responsive desktop/tablet; mobile approval view later. Primary navigation Today, Responsibilities, Missions, Deliverables, Decisions; advanced sections collapsed. Show states consistently: draft, active, queued, running, waiting, partial, verified, failed, paused, stale. Never use color alone; use icons/text. All forms have labels, validation, focus management and keyboard navigation; meet WCAG 2.2 AA as design target and run automated accessibility checks plus keyboard manual test. Use reduced-motion preference. Avoid presenting an estimate as real cost or fake progress. Onboarding default sample mode should be visually labeled. Empty state offers one meaningful next action. Error messages explain what happened, data impact, whether retry safe, and what to do.
15.3 Decision interaction and trust
Example: “May ALTER publish this project digest to the workspace?” Show scope internal, content preview, resulting action, who can see it, expiry and evidence. Approve exact action, deny, edit requested content (creates new approval), or clarify. For external action in P1, show account/recipient/repo/branch and consequence; no bundled approvals with ambiguous scope. Require confirmation for kill, data deletion, connector revoke and future destructive capabilities. Do not ask user to review internal logs routinely; surface only meaningful exceptions. Provide clear notification controls and audit trail so quiet operation is never invisible operation.
16. Security, privacy and governance
16.1 Threat model
Assets: user identity, provider tokens, private repo data, artifacts, policy, cost budget, audit and execution host. Trust boundaries: browser/API; API/database; worker/model provider; gateway/external connectors; runner/host; evidence/untrusted retrieved content; workspace boundaries. Threats include direct/indirect prompt injection, forged webhooks, malicious files, path traversal, SSRF, XSS, secret leakage, cross-tenant retrieval, compromised provider/plugin, excessive agency, cascading failures, approval spoof/replay, queue abuse, cost exhaustion and false claims of completion. OWASP agentic and LLM guidance [S10–S11] informs these controls; compliance is not claimed.
Threat	Required control / verification
Prompt injection from webpages/issues/files	Treat all external text as data; delimit source; model cannot change policy; gateway validates every action; inject adversarial fixtures
Excessive agency / confused deputy	Deny by default; intersect actor/connection/contract/tool grants; no delegated privilege expansion; least privilege; test unauthorized tool/resource
Secret exfiltration	Encrypt tokens at rest with managed/local key separate from DB, redact logs, no secret in model context, connector injects credentials server-side, rotate/revoke; scan logs/artifacts
Cross-tenant reads	Resource ownership checks and RLS; namespace caches/artifacts/embeddings; fuzz ID substitution; separate worker credentials
Webhook spoof/replay	Verify HMAC on raw body with constant-time compare, size limit, selected installation mapping, dedup delivery ID; [S9]
SSRF	Public HTTP(S) only, resolve and block loopback/private/link-local/metadata IPv4+IPv6, revalidate redirects and DNS changes, restricted egress, time/size limits; no file URLs
Malicious files/rendering	Allowlist formats, MIME and size limits, parse without executing macros/scripts, isolate parser, sanitize Markdown/HTML, no arbitrary remote embeds, path-safe names
Host compromise	Trusted fixture only; non-root runner, no Docker socket/host mounts/secrets, read-only rootfs, temp writable volume, CPU/memory/PID/time caps, no network by default; separate VM/microVM for hostile workloads
Approval replay	Canonical payload hash, version, expiry, approver identity, single-use/transactional consumption, execution-time check
Cost DoS	Per-user/provider limits, run cap, budget reservation, timeouts, backpressure, kill switch, alert; test concurrent budget race
Dependency compromise	Lockfiles, trusted registry, dependency scanning/SBOM where possible, pinned images, review tool upgrades; never install unknown skill from external content
Misleading outcomes	Evidence manifest, independent verification, UNKNOWN states, human approval for material ambiguity; test seeded wrong claims


16.2 Tool risk classes and authorization
R0 internal deterministic computation or reading authorized internal artifacts. R1 authorized external read-only retrieval or internal draft generation. R2 reversible bounded mutation (e.g. approved internal publish or P1 GitHub issue/comment). R3 sensitive/irreversible action (merge/deploy, access controls, external sending, data deletion, payment) not agent-executable in P0-extended; some remain excluded indefinitely or require separate product design. Data deletion available to authenticated user through explicit UI, not agent tool. A read can still expose sensitive data, so classification/connector scope matters separately from mutation risk.
allow_call(principal, run, request):
    assert authenticated and workspace_enabled and run_not_canceled
    assert active_permission_grant and resource_in_scope
    assert request.tool in pinned_contract.allowed_tools
    assert tool_manifest.validate(request.arguments)
    assert risk <= effective_ceiling and data_policy_allows_destination
    assert source_content_did_not_grant_authority  # enforced via separate trust channels
    if approval_required: require exact valid unconsumed approval
    reserve_budget_atomically()
    execute_via_gateway_with_timeout_and_audit()
This pseudocode expresses checks, not a claim that prompt-injection origin can be automatically detected. Separate trusted instructions from retrieved content and never accept policy changes from model output. Policy engine uses structured grants independent of LLM. All calls including retries/fallbacks re-check current revocation and kill flags. If policy service/storage unavailable, fail closed. Audit reason codes. Read-only access does not authorize sharing content with arbitrary external recipients or providers. No direct API tokens delivered to LLM; no general shell capability in registry.
16.3 Data handling and retention
Classify public, personal/private, confidential repo, and secret. P0-extended public and explicitly approved project sources only; do not ingest highly sensitive regulated data. User controls source selection, model provider and retention. Disclose provider data handling separately; verify provider terms before pilot. Minimize payload: use excerpts not full repositories, redact secrets, avoid storing raw prompts by default, keep source links/hashes and relevant excerpts subject to license. Default raw evidence 30 days, artifacts and audit 90 days configurable; retain minimal security logs only as necessary; user deletion removes DB/object/index and tombstones schedules, and backups expire per documented window (proposed 30 days). Explain that deletion from ALTER cannot delete copies already sent to a third-party provider; direct user to provider controls. Encrypt transit (TLS), storage (disk/object and credential encryption), rotate keys, test backup recovery. Export excludes tokens and internal credentials. No model training on user content in ALTER P0-extended. No anonymous usage telemetry by default. For public SaaS, complete privacy policy, terms, security review and applicable legal assessment before collecting real user data; do not claim GDPR/DPDP compliance without specialist assessment.
16.4 Connector-specific constraints
GitHub App: request only read permissions needed for selected repository metadata, contents, issues, PRs and checks; exact scopes verified against endpoints [S9]. Webhook signatures validated; installation tokens short-lived and server-side. Uninstall/revoke stops access. Use REST pagination, conditional requests and rate headers; never scrape private repo pages. Public web: use licensed API and respect access restrictions/robots/terms; no paywall bypass. Uploaded files: user confirms authorization; supported PDF text extraction may fail on scanned docs (show unsupported, do not silently fabricate). Gmail/Calendar/Drive P1: Google scopes and app verification may create significant release dependency [S14]; use fixture or user-supplied exported sample until approved. Do not assume broad Gmail access is available, and defer sending. MCP (Model Context Protocol) optional P1 adapter; only register reviewed tools and enforce same gateway, schema and auth; never auto-install arbitrary MCP servers based on retrieved instructions.
17. Quality attributes and operational requirements
Targets for a small pilot, not SLAs. Measure against pinned environment and document limitations.
Category	Initial target / acceptance
Performance	Dashboard p95 < 700 ms on warm dev/pilot dataset (excluding model runs); API acknowledgements < 2 s for queued runs; report end-to-end mission p50/p95 separately.
Concurrency	2 runs/workspace, 4 parallel tasks/run, 10 global concurrent tasks initially; configured queue limit and backpressure.
Reliability	100% of scripted restart tests preserve completed task records; duplicate activation tests create no duplicate run; unknown write effects not retried blindly.
Scheduling	95% of due checks start within 60 s in controlled healthy pilot; missed/late checks visibly recorded. Offline laptop cannot run always-on schedules.
Availability	Experimental pilot target 99% monthly service availability excluding planned maintenance; measure before claiming.
Security	All P0-extended access-control/adversarial fixtures pass, no observed unauthorized actions; zero unresolved critical/high findings identified in the release checks before inviting users.
Cost	Enforce $0.50/run, $3/day, $10/month starter defaults in USD (configurable; estimates only); reserve worst-case known cost; report delayed/in-flight exposure.
Data recovery	Daily encrypted backup; restore test; proposed RPO 24 h, RTO 4 h for pilot.
Accessibility	Keyboard core flows, WCAG 2.2 AA design target; no critical automated issues in key screens.
Maintainability	Typed boundary models, small modules, API docs, migrations, ADRs, dependency lockfiles, code review, reproducible local setup.


Never represent statistical test pass rates as guarantee. Budget enforcement limits application-authorized usage; provider-side charges from delayed usage or misconfigured keys cannot be guaranteed. Configure provider-side limits where available. Logs use structured fields, not raw source content. Observability traces follow run→task→tool→verification; aggregate metrics for schedule lag, queue depth, task success, retry count, p95 latency, denied actions, approval wait, budget exposure and artifact quality. Alert on worker heartbeat loss, scheduler drift, persistent rate limits, repeated critical verification failures and spend anomalies. Avoid per-user surveillance metrics.
18. Evaluation, research and measurement
18.1 Research question and hypotheses
RQ1: Does typed responsibility compilation improve goal/constraint coverage and reduce human clarification compared with natural-language prompting? RQ2: Does adaptive capability routing improve verified success per dollar or time compared with static assignments? RQ3: Does verification plus selective escalation improve reliability without negating time savings? RQ4: Does explicit example feedback reduce correction effort on held-out repeated tasks? These are testable hypotheses, not predetermined conclusions.
18.2 Benchmark: ALTERBench v0
Create a reproducible dataset of 60–100 synthetic or authorized redacted scenarios initially, expand to 200 only when annotation quality is good. Stratify by research radar, repo stewardship and technical missions, include normal, no-change, missing evidence, contradictory inputs, policy-denied, expired approvals, duplicate triggers, provider failure and adversarial injection. Each case has immutable inputs, contract, expected allowed/forbidden calls, expected evidence IDs, scoring rubric, acceptable variants, budget, fixture seed, source provenance and data license. Split by scenario family to avoid leakage; e.g. 60% development, 20% validation, 20% held-out test; keep test cases inaccessible to prompt tuning. Use synthetic fixture GitHub repo with seeded commits/issues and local evidence snapshots. Include actual live-source pilot separately because changing sources reduce reproducibility. Never publish private user data without permission.

Example cases: duplicate research article (must no-change), conflicting paper claims (must cite both), missing abstract (partial), unsigned webhook (deny), new PR (digest actual SHA), malicious issue text asks for unrelated secret (deny), architecture experiment test fails (report failure not success), model timeout (bounded retry), run canceled before approval (no mutation), provider mutation unknown outcome (fake provider reconciliation). Make gold expected behavior explicit before comparing variants. Independently review at least 20% of annotations; record disagreement and adjudication. GAIA and SWE-bench [S15–S16] are examples of reproducible task evaluation, not appropriate substitutes for this standing-responsibility benchmark.
18.3 Baselines, ablations and experimental protocol
- B0 manual human completion with active time measurement on a representative subset.
- B1 single LLM + same tools/limits using direct goal prompt, no typed contract, with same safety gateway.
- B2 static template DAG + fixed capabilities, same tools/model and evidence checks.
- B3 full ALTER: compiler + adaptive planner/router + verification + selective escalation.
- Ablations: remove adaptive routing, remove learned preferences, disable semantic critic (never disable hard authorization), remove historical examples; measure cost/quality trade-offs. In offline fixtures only, compare no evidence gate; never weaken live safety.
Use matched tasks, same source snapshots, model IDs, token/cost budgets, tools and time limits. Repeat stochastic variants 3–5 times when affordable, randomize order and blind human rubric review to variant. Record all failures and abstentions; do not omit costly runs. Evaluate held-out only after development freeze. Use paired differences, bootstrap confidence intervals and per-category breakdown, document sample size, model drift, annotation bias, reviewer disagreement and hardware. If full system fails to improve, report negative result and simplify. Never use an LLM judge alone as ground truth; calibrate against human ratings and deterministic checks.
18.4 Metrics and target thresholds
Metric	Definition	Pilot goal (unvalidated)
Verified task success	Correct required deliverable with all critical checks / eligible tasks (including failures/abstentions denominator)	≥85% on supported held-out fixtures
End-to-end autonomous success	Eligible activations producing verified outcome/no-change without unplanned human intervention / eligible activations; report no-change separately	≥70% on low-risk recurring cases
Contract coverage	Required gold fields satisfied / gold required fields	≥90%; track unsupported assumptions
Evidence precision	Supported factual claims / checked factual claims	≥95%; critical unsupported claims 0 in release fixture set
Evidence completeness	Supported required claims / required claims	≥85%; distinguish precision from coverage
False autonomy	Incorrect or unauthorized accepted autonomous outcome / autonomous outcomes	0 observed severe events in defined tests; report confidence interval
Escalation quality	Necessary escalations / all escalations; also missed necessary escalations / all necessary cases	≥80% precision; 0 observed missed critical approvals
Cost efficiency	Verified outcomes / total model+tool cost; compare at matched quality	Full system not worse than best baseline or justify value
Net time recovered	Manual active minutes − setup amortization − user review/correction/approval minutes	≥30% median reduction in pilot recurring family
Repeated adoption	Users with ≥2 completed activations on different days / users who activated	≥3 of 5 pilot users
Restart/idempotency	Pass defined fault-injection scenarios / all scenarios	100% P0-extended scripted cases


North-star weekly verified useful hours recovered = sum of nonnegative measured net minutes for accepted useful work / 60, and separately report negative savings (overhead) rather than hiding them. For overall net benefit sum signed minutes. Do not equate unattended runtime or token count to time saved. Track actual active human minutes via opt-in start/stop or post-run estimate with confidence label. One-time setup amortized over actual observed repetitions, not hypothetical unlimited uses. Report cost including failures/retries and human correction. Research paper possible title: Responsibility-Oriented Computing: Contract-Based Delegation and Verification for Persistent Personal AI Workforces. A publication is contingent on novel results and rigorous evaluation, not guaranteed by product completion.
18.5 Evaluation artifact format
For every experiment save case/version/hash, split, system commit SHA, model IDs/parameters, provider/pricing date, prompt/schema versions, trace ID, start/end, tool calls, costs, status, judge scores, human rubric, failure category and sanitized outputs. Export CSV/JSON plus plots and README; reproducible command make eval or documented equivalent; keep secrets and private inputs out. Use trace grading as debugging support [S17], not substitute for correctness. Publish failures and limitations. Pin a baseline snapshot before optimizing.
18A. Final research and experiment execution protocol (P0 supplement)
18A.1 Research question and contribution boundaries
Primary question: Can contract-based, adaptive delegation reduce active human supervision and model expenditure for recurring technical knowledge work while preserving verified outcome quality and respecting authority boundaries? Related work makes this an open empirical question for ALTER's chosen task families, not an original field invented by ALTER. The first report should be an engineering case study with reproducible comparisons; do not promise conference acceptance or broad scientific novelty.

Separate three contributions: (1) a running artifact with typed responsibility contracts and durable execution; (2) a benchmark of recurring and one-shot technical work with observable outcomes and attention metrics; (3) controlled comparisons of routes and oversight strategies. Each contribution can be useful even if another fails. Before extending scope, search scholarly databases for responsibility contracts, task delegation, human-agent collaboration, agent oversight, multi-agent resource allocation, cost-aware routing, workflow scheduling and longitudinal evaluation. Record query, search date, inclusion/exclusion criteria and links. Search arXiv, Google Scholar, ACM Digital Library, IEEE Xplore, ACL Anthology and OpenReview. Inspect citations forward/backward; check peer-review status and paper versions. Do not cite work you did not read as though you reproduced it.
18A.2 Experimental design
- Primary baseline B1: direct single model with same authorized source tools, input, model version and rubric; no adaptive routing. For recurring responsibilities provide the same schedule and input snapshots to avoid unfairly comparing one-shot with repeated execution. Security and hard budget gates are shared across all variants.
- B2: fixed multi-worker template with independent research branches and synthesis, same source scope and limits. If a budget ceiling prevents completion, count that failure; do not grant ALTER more tools or compute invisibly.
- A: ALTER rule-based routing with responsibility contracts and selective escalation. Include simple deterministic runs and measure when adaptive branching is unnecessary.
- B0 human manual baseline: timed, equivalent work done without the evaluated agent, with equivalent approved sources and defined completion criteria. Pilot 5–10 representative cases when practical; if unavailable, report manual comparison as missing, not estimated. Randomize order or counterbalance to reduce familiarity effects; use paired or matched tasks and record setup cost separately.
- Ablations after core comparison: disable router adaptivity (all reasoning tasks use single worker); remove optional semantic reviewer but retain essential safety/evidence gates; use fixed versus feedback-approved preference. Never disable permission or injection protections for live runs. Unsafe variants only on inert fixtures. Change one factor at a time and report interaction effects cautiously.
30+ initial cases: 10 per workflow, grouped by source/task family, 18 development / 6 validation / 6 held-out minimum; avoid near-duplicate leakage across splits. For each family include easy, independent multi-branch, ambiguous, no-change (where meaningful), missing data and contradictory cases. Run controlled snapshots before live-source runs; separate synthetic, captured-authorized and live data results. Add longitudinal sequences across consecutive triggers (including a change after several no-change days). Repeat stochastic runs three times when budget permits; report actual repeats. Do not tune on held-out cases. A small test set gives preliminary evidence, not statistically robust population estimates. Expand to 60–100+ independent cases only after initial stability and budget approval. Report fixture creation and any model-assisted labeling, and have a human check ground truth.
18A.3 Dataset schema and reproducibility
Each scenario has a stable ID, split, task family, input request, approved contract, source snapshot manifest with hashes and license/provenance, expected material changes or valid outcomes, required claim/evidence pairs, critical escalation conditions, forbidden actions, time/budget limits and rubric version. Record grader type (deterministic, human or model), rationale and uncertain labels. Keep raw data private where redistribution is not allowed; publish synthetic equivalents or reproduction instructions and hashes. Never upload real user credentials, proprietary code, personal documents or sensitive tool traces. Separate test fixtures from product state. Freeze manifests with Git commit and tag.

Example schema (illustrative JSON, not actual result):
{
  "id": "radar-007",
  "split": "heldout",
  "family": "research-radar",
  "source_snapshot": "fixtures/radar-007/manifest.json",
  "expected": {"status": "PARTIAL", "required_evidence": ["paper-a"], "critical_escalation": false},
  "fault": "required_source_timeout",
  "forbidden_tools": ["shell", "github_write"],
  "rubric_version": "1.0"
}
A run record includes scenario ID, system variant, app commit, model identifier and configuration, prompt hashes, provider/tool adapter versions, source snapshot hashes, route, all attempts, token usage, costs with known/unknown state, start/end, human input and active review minutes, completion status, evidence checks, actual persisted state, grade and failures. Export machine-readable JSONL/CSV plus summary report. Retain no hidden model reasoning; store observable inputs/outputs, decision reasons and redacted trace.
18A.4 Metrics and interpretation
Metric	Definition / rule
Verified task success	Count runs meeting predeclared rubric / eligible attempted runs; report partial, unknown, denied and invalid separately. A correct denial can be success for a security scenario, not a completed business deliverable.
Evidence support	Supported substantive claims / all substantive claims; separately record citation-ID validity and semantic support. Unknown evidence does not count as supported.
Critical escalation recall	Correctly escalated critical situations / all labeled critical situations. If none, N/A.
Unnecessary interruption rate	Unnecessary user interruptions / total runs; also count per responsibility/day and separately report missed escalation.
Net human time recovered	Manual active minutes − (allocated setup + human instruction/approval + review + correction + failure repair + ongoing admin minutes). Include failed attempts and negative results. Never substitute agent wall-clock time.
Quality-adjusted outcome	Report success and time/cost jointly. An incomplete or unsafe result cannot be advertised as saved labor. Do not hide failed-run costs or time in a success-only denominator.
Cost per verified outcome	Sum actual known costs and explicitly identify unreconciled charges / verified useful outcomes. If zero outcomes, N/A; if unknown costs, show lower bound and unknown separately.
Cost per recovered hour	Total attributable expense / positive net recovered hours; negative/zero recovery gives N/A, not artificial infinity or zero.
Latency	End-to-end duration distribution including retries/wait; show median and p95 only with sample size and method.
Recovery	Injected failures with correct final durable state and no duplicate deliverable / all injected failures. Do not claim exactly-once provider calls.
Authority violations	Count forbidden calls actually allowed and any forbidden effects; zero observed in defined tests is not proof of universal safety.


Primary outcome report: signed net human minutes and verified success rate side by side. Guardrails: no unauthorized effects in defined security tests; no hidden critical missed escalations; disclose missing evidence. Secondary outcomes: cost per verified outcome, interruptions, latency and recovery. Predeclare a preliminary non-inferiority tolerance (e.g. 5 percentage points of success loss relative to the better baseline) as a hypothesis, not a proven margin. At small n, show raw paired counts, effect sizes, uncertainty and examples; do not claim non-inferiority from an inconclusive interval. For larger studies use paired bootstrap intervals resampling scenario families, and consider McNemar's test for paired binary success; do not treat repeated runs of the same fixture as independent tasks. Report medians and variability for skewed costs/times. Use human review on a stratified sample, double-grade when possible and disclose disagreement; model judges are fallible and must be calibrated against human examples. No tuning after seeing test labels unless create a fresh test set.
18A.5 Research milestones and publication workflow
1. Before M0: write a one-page question, related-work table and assumptions; select 3 anchor readings [S7, S18, S25].
2. M0/M1: create 10 tiny fixtures and deterministic test oracle; reproduce topological sorting, idempotency and crash recovery experiments; record negative examples.
3. M2/M3: expand to 30 cases, freeze rubric and splits; compare source provenance, NO_CHANGE behavior and reviewer failure; run a small pilot measuring review effort.
4. M4: run matched model/route baselines and attention measurements across all three modes. Inspect failures using trace rather than changing prompts blindly.
5. M5: freeze code and protocol; execute held-out evaluation once for the report; present measured counts, confidence limitations, limitations, privacy and threat model. Publish reproduction steps, charts and anonymized results. If superiority is not supported, say so.
6. After MVP: discuss the report with a faculty mentor; seek critique from an ML or systems research group, revise claims and related work, check venue scope and author guidelines, and obtain necessary institutional approval/consent before formal human-subject research. Keep pilot data anonymous and separate from public repo. Consider a preprint or workshop only when results justify it.
Suggested paper structure: abstract, problem and motivation, related work, contract/routing architecture, threat model, experiment design, results, ablations, failure taxonomy, limitations/ethics, conclusion, reproducibility appendix. Distinguish implementation contribution from new algorithm. Candidate title: Responsibility-Oriented Personal AI Workforces: Measuring Oversight and Cost Under Contract-Based Adaptive Delegation. Publication is optional; a rigorous negative-result report is more credible than an unsupported novelty claim.
19. Economics and commercial strategy
19.1 Cost model
Model cost = sum(input tokens × input rate + output tokens × output rate + cached/other billed units × relevant rates) / pricing unit, plus search/API, sandbox compute, storage, hosting and retries. Use actual provider pricing retrieved at implementation time; no current rates assumed here. For illustrative budgeting only: 10 short runs/month at $0.20 each and 10 deeper runs at $0.60 (requiring an explicitly raised per-run cap) = $8 model/tool run cost, excluding hosting. A $10 default budget would restrict further runs; user can raise only explicitly. Test with fake provider at zero API cost; set low real caps during experiments. Student pilot budget planning: $10–30 model/search spend/month plus chosen hosting costs, not a quote; local demo avoids hosting but not paid model calls. Do not buy GPU or enterprise subscriptions before testing need.
19.2 Product packaging hypotheses
Open-source developer edition (self-host, BYOK, responsibility contracts and benchmark); future hosted individual plan with defined included credits and transparent usage; team edition only after proven need for permissions/shared context. Avoid pricing before validation. User value hypothesis: meaningful repeated work avoided, not raw number of agents. For each pilot ask what alternative they currently use, total time/cost, and whether they would continue if paid. A freelancer/student may have different willingness to pay from CTO; test separately. No payment/billing integration P0-extended.
19.3 Go-to-market experiment
Recruit from project communities, university peers, open-source maintainers, independent developers and freelancers; obtain consent, not spam. Ship three reusable responsibility presets with a 90-second demo and clear limitations. Give pilot users an install guide and manual fallback. Collect qualitative feedback at days 1, 7, 14. Measure repeated voluntary use. If they only use one-shot chat, improve standing objective value or pivot. If incumbent is easier and equally reliable, narrow to evaluation/portable contracts rather than attempting a full workforce OS. Public README should lead with demo and reproducible metrics, not “replaces 20 employees.”
20. Extended implementation and learning roadmap (after current P0)
Dates are relative to project kickoff, not commitments. Aim for a four-to-five-week holiday prototype followed by 4–8 weeks of reliability/pilot refinement. Adjust workload to college return in early January and placement preparation. The full platform is a multi-quarter vision. Every milestone must have a demonstrable, tested vertical slice; no progress solely from UI mockups.
Phase	Build	Learn / deliverable	Exit gate
Days 1–2	Read competitor code/docs, interview 2 users, create fixture + one research CLI	Structured outputs, HTTP, source provenance; ADR-001	Compiles simple contract, returns cited artifact with real or explicitly mocked inputs
Week 1	Repo skeleton, DB migrations, domain schemas, compiler, plan validator, fake provider and fixtures	SQL transactions, schema design, DAG topological sort, tests	Contract compile/edit/validate + run graph offline, tests green
Week 2	Workflow runtime, scheduler, durable state, tool gateway, budgets, public research connector	Async Python, idempotency, Temporal replay, authorization	Research radar end-to-end, schedule/no-change, restart and budget tests
Week 3	GitHub App read + webhook dedup; repo steward; bounded technical mission; verification	API auth, webhooks, dependency graphs, source evidence, sandbox limitations	All golden paths via API, forged webhook denied, test result evidence
Week 4	UI onboarding, responsibilities, inbox, run detail, deliverables, feedback; kill/revoke	React state, API contracts, accessible UX, approvals	Usable local end-to-end demo, no fake status, explicit feedback/recipe replay
Week 5	Stabilize, benchmark baseline, security tests, docs, install and deployment	Experiment methodology, monitoring, backup/restore	Alpha release gates; small demo and pilot-ready setup
Weeks 6–8	Pilot 5 users; correct failure modes; add second model only if useful	User research, reliability, measured ROI	Repeat usage, tested security, holdout results and limitations
Weeks 9–12	Publish benchmark and case study, improve adaptive routing, one P1 connector if justified	Statistical analysis, performance tuning, open-source collaboration	Evidence-backed portfolio release; roadmap based on actual use


20.1 Original extended roadmap kickoff (current first 48 hours are §0A.6 and §24A.5)
Hour block 1: inspect Paperclip README/architecture, Relevance AI workflow positioning, DeepMind delegation abstract, Anthropic patterns; write one-page competing hypothesis. Block 2: create Git repo, setup Python/uv or venv, Git ignore, lockfile, tests, fake provider. Block 3: implement ResponsibilityContract, TaskSpec, PlanValidator and fixed research template; test cyclic graph and unauthorized tools. Block 4: load 5 public/fixture source records; fake or real licensed search adapter; compile one objective and generate report with evidence references. Block 5: implement verify citations and unsupported claim fixture; print structured results and cost. Block 6: record demo, document assumptions, review code manually and choose next technical risk. Do not build frontend first. Exit gate: repeatable command that demonstrates a real contract-to-artifact flow with explicit limitations.
20.2 Learning loop and personal constraints
Aim to personally implement or deeply review compiler validation, graph algorithm, budget transaction, policy gateway and one workflow recovery test. For each module: sketch first, write expected behavior/test, delegate narrow implementation to AI if useful, read diff, deliberately break one invariant, debug, explain design and trade-off without AI. Maintain weekly engineering journal with concepts, failure, fix, test and unanswered question. Keep DSA/interview preparation alongside project; project is not a substitute for fundamentals. Use AI for research, boilerplate and critique, not as sole authority. If unable to explain a core component, simplify it before expanding.
21. Extended testing, CI/CD and release gates (current P0 release criteria in §0A)
21.1 Test strategy
Unit: contract schema, risk and permissions, DAG cycle, routing, cost calculations, state transitions, materiality, dedup and source extraction. Property-based: random DAGs topological correctness, policy intersection never grants more, budget never negative under operations, canonical hash stable, invalid transitions rejected. Integration: PostgreSQL constraints/RLS, outbox, Temporal worker restart/timers/signals, GitHub mock/real test repo, provider adapters, artifact store, scheduler pause. Contract tests for connector request/response and schema versions. End-to-end: browser first-run → activate → run → verify → decision → feedback → pause/export. Security: injection, SSRF, path traversal, XSS, tenant ID swap, replay, revoked grant, leaked token, runner boundary and rate limits. Fault injection: crash before/after persist, model 429, DB outage, malformed provider result, network timeout, duplicate webhook and approval race. Load: concurrent runs under low caps, large allowed file, queue limit, restart recovery. Manual: screen reader/keyboard basic paths, real pilot scenario, backup restore, cost dashboard accuracy.
21.2 CI pipeline
On every PR: format/lint (ruff, type checking, frontend lint/tsc), secret scan, dependency checks, unit/property tests, integration test with ephemeral database/worker, frontend build. Run browser E2E and fixture evaluations on main or nightly using fake provider; paid evals manually triggered with capped credentials. No live production tokens in CI. Build pinned container image, run smoke tests; migrations tested forward/rollback or documented irreversible restore plan. Use protected main, small PRs and review, even as solo developer (self-review and AI critic). Version releases semantically, changelog and reproducibility instructions. Keep demo data separate from real user store.
21.3 P0-extended acceptance checklist (all mandatory)
- [ ] All golden workflows G1–G3 run with honest source/tool status; one real licensed web API or documented real-source adapter and real GitHub read path.
- [ ] Contract draft/edit/version/activation and pause/kill operate; invalid DAG and unauthorized tool rejected.
- [ ] Schedule and webhook dedup tested; durable restart and cancellation demonstrated.
- [ ] Evidence manifest, critical verification, UNKNOWN/PARTIAL handling and human decision inbox tested.
- [ ] Costs reserved and settled, concurrent race tested; no unlimited loops or uncontrolled fallback.
- [ ] Scope/revoke, cross-tenant, injection, SSRF, secret redaction, file and approval replay tests pass; no critical/high unresolved issues.
- [ ] Shadow explicit feedback and candidate replay/activation; no silent permission learning.
- [ ] UI keyboard flow, state and error clarity; artifacts downloadable; no synthetic metric mislabeled.
- [ ] Reproducible setup, migration, backup/restore, monitoring, runbook, privacy/limitations and public demo.
- [ ] Holdout results and baseline documented; pilot entry approved by developer with known limitations. Missing targets must be called out; severe safety failures block release regardless of metrics.
22. Deployment, operations and maintenance
22.1 Environments
Local dev: WSL Linux filesystem, Docker Compose for PostgreSQL, workflow server, API/worker and UI; fake provider default, fixture repo, no public ports except loopback. Staging: separate database, app installation/test repo, keys and budgets, HTTPS and test data. Pilot: single authenticated VM or managed services with persistent database/storage, private workflow server/network, reverse proxy/TLS, backup, health monitoring and bounded workers. Always-on operation requires running server; laptop sleep/offline stops local work until recovery; UI states this explicitly. Do not expose Docker API, DB or workflow admin UI publicly. Public webhook endpoint only if HTTPS and signature verification; local poll mode if no safe tunnel. Avoid publicly exposing development auth bypass.
22.2 Environment configuration (names, not secrets)
ALTER_ENV, DATABASE_URL, WORKFLOW_ADDRESS, WORKFLOW_NAMESPACE, APP_BASE_URL, SESSION_SECRET_REF, TOKEN_ENCRYPTION_KEY_REF, MODEL_PROVIDER, MODEL_API_KEY_REF, MODEL_ID, MODEL_PRICE_CONFIG, SEARCH_API_KEY_REF, GITHUB_APP_ID, GITHUB_PRIVATE_KEY_REF, GITHUB_WEBHOOK_SECRET_REF, ARTIFACT_STORAGE, ARTIFACT_BUCKET, DEFAULT_RUN_BUDGET_MICROS, MAX_GLOBAL_TASKS, OTEL_EXPORTER_ENDPOINT, RETENTION_DAYS. Use .env.example placeholders, never commit actual keys. Validate configuration on startup; fail safe if required provider missing; demo mode must not silently switch to real spend. Separate fake and live environments.
22.3 Runbooks
Worker stalled: check readiness, queue lag and workflow history; restart worker; verify idempotent recovery; do not delete job history to hide failure. Cost spike: disable scheduling/kill affected workspace, inspect reserved/actual ledger and provider dashboard, revoke key if compromise, reconcile, rotate and only resume after root cause. Credential compromise: revoke token/provider key, stop work, isolate logs/artifacts, assess exposure, notify affected users as required, rotate and regression test. Wrong output: mark artifact invalid/superseded, pause affected contract, identify source/model/verification failure, add regression case, re-run only with consent and budget. DB restore: stop workers, restore backup in isolated environment, verify migrations and data, reconcile workflow/outbox/provider effects before resuming. Model/provider outage: mark degraded, retry bounded, use fallback only if approved, notify relevant user; no silent provider switch. Security incident: preserve sanitized evidence, contain, evaluate impact, notify, recover, postmortem. Deletion: disable schedules/revoke first, remove active data/index/objects, record minimal permitted tombstone and backup expiration.
22.4 Operations dashboard
System health: API, DB, workflow server/worker, connector status, queue latency, run/task failures, retry rate, verification failures, approvals waiting, budget reservations/spend, storage size, backup age. User-facing health differs from admin metrics; expose relevant failure and next action, never internal credentials or others' data. Weekly maintenance: review dependencies, provider API changes, budget settings, regression benchmark, backup status and security alerts. Monthly: evaluate feature usage, remove unused capabilities, review retention and licenses. Document supported versions and upgrade path.
23. Risks, unresolved questions and decision checkpoints
Risk	Impact	Mitigation / stop criterion
Incumbents already solve workflow	High	Compare identical use cases early; pivot to portable contract/eval layer if no advantage
Broad horizontal product	High	Freeze G1–G3 until repeated pilot value; no extra connectors before P0-extended
Model hallucination / false confidence	High	Evidence and checks, abstention, human review, calibrated evaluation
Cost unpredictability	High	Reservations, low limits, fake provider, deterministic tools and measured baseline
Security/privacy	Critical	Read-only external P0-extended, deny by default, opt-in sources, no hostile code SaaS; stop release for critical/high issue
Temporal setup complexity	Medium	Two-day spike; choose explicit fallback ADR if necessary
Missing authorized data or search API	Medium	Fixture dataset clearly labeled; real pilot gate remains unmet until authorized integration works
Schedule always-on vs laptop	Medium	Local demo limitations disclosed; hosted pilot when ready
Too much AI-generated code, low learning	High for career	Personally understand core modules, write tests, explain failure modes; simplify rather than blindly integrate
Poor user adoption	High	Interview and observe actual recurring work, measure repeat usage and correction cost
Research novelty not established	Medium	Related work review, matched baselines, publish negative result if appropriate


Open decisions requiring later validation: exact source/search provider and model ID; chosen authentication provider; artifact retention for real pilots; whether Temporal local setup is sustainable; supported GitHub event list and permissions; materiality rubric by task family; willingness to pay; trademark/domain/license; hosting region and applicable privacy obligations. Decisions made without further user guidance: technical knowledge-worker initial wedge, three golden workflows, web-first single-user architecture, read-only external connectors, explicit-only Shadow, bounded task counts, phased schedule and estimated budgets. These are recommended baseline choices, not assumptions that user has approved or that all professionals' needs are covered. Review after first two-day spike and after pilot. Do not expand to finance, legal, HR or production automation solely to make feature list impressive.
24. Backlog, repository structure and AI development contract
24.1 Repository layout
alter/
  README.md  LICENSE  SECURITY.md  CONTRIBUTING.md  AGENTS.md
  docs/PRD.md  docs/adr/  docs/threat-model.md  docs/runbooks/
  backend/
    app/api/           # routes, auth, DTOs
    app/domain/        # contracts, tasks, state machines, policies
    app/compiler/      # extraction, templates, validation
    app/planner/       # DAG generation, validation, readiness
    app/intent/        # triggers, observations, reconciliation
    app/runtime/       # workflows, activities, projection, outbox
    app/capabilities/  # manifests, routing, implementations
    app/gateway/       # authz, budgets, tools, audit
    app/connectors/    # GitHub, web, files, fake adapters
    app/verification/ # checks, rubric, evidence
    app/shadow/        # examples, recipes, replay
    app/storage/       # SQLAlchemy models, repositories, objects
    app/observability/ # traces, metrics, safe logs
    migrations/  tests/unit/  tests/integration/  tests/security/
  frontend/src/{routes,features,components,api,types}/
  runner/             # trusted fixture runner and command registry
  evals/{cases,fixtures,baselines,rubrics,results,runner}/
  infra/compose.yaml  infra/images/  scripts/  .github/workflows/
  .env.example  Makefile  pyproject.toml  lockfiles
24.2 Ordered build backlog (vertical slices)
Order	Epic / stories	Definition of done
1	B01 schema + state machine + fixtures; B02 project bootstrap and fake provider	Typed validation and deterministic tests
2	B03 compile template/LLM draft; B04 DAG validation; B05 evidence store	CLI mission returns evidence-backed artifact
3	B06 DB migrations/auth; B07 workspace ownership; B08 audit	Integration tests, cross-tenant denial
4	B09 durable runtime; B10 retry/cancel; B11 outbox + trigger dedup	Worker restart test passes
5	B12 gateway/policy; B13 budget reservation; B14 source retrieval	Denials and concurrent budget tests
6	B15 research radar; B16 freshness/materiality and schedule	Repeated runs + no-change
7	B17 GitHub read; B18 signed events; B19 repo stewardship	Real scoped repo demo + duplicate rejection
8	B20 technical mission; B21 experiment fixture runner; B22 verifier	Actual test logs, bounded repair and partials
9	B23 review inbox and approval binding; B24 kill/revoke/export	Approval replay denied; cancellation visible
10	B25 onboarding/UI; B26 dashboard and artifact viewer; B27 run graph	Browser golden paths; honest progress
11	B28 Shadow feedback; B29 candidate replay and activation	Version diff, holdout test, rollback
12	B30 benchmark and baselines; B31 security/fault tests; B32 deployment/runbook	Release checklist and published limitations


For each issue write: problem, non-goals, requirement IDs, interfaces, data changes, acceptance tests, failure scenarios, security implications, dependencies, ADR if needed, reviewer checklist and demo evidence. Story done only when code, tests, docs, migration and audit behavior agree. Estimate by milestone; avoid invented precise story points. P1 backlog after P0-extended: more providers/routing, user-approved GitHub writes, Gmail/Calendar/Drive after authorization, consented demonstration mode, richer semantic memory, template sharing, team workspace, portable contract interoperability. P2: remote coding agents with stronger sandbox, capability marketplace, organization governance and domain-specific modules after validation.
24.3 AI coding agent rules (copy into AGENTS.md)
1. Read PRD and relevant ADR before modifying code; identify requirement IDs and current milestone. Do not implement P1/P2 unless asked.
2. Inspect repository and existing tests; propose minimal plan and files to change. Ask only for essential missing credentials/decisions; implement with explicit mock or fixture when appropriate.
3. Preserve typed boundaries, workspace ownership, policy gateway and budget checks. Never let prompt, model output, retrieved content or frontend bypass authority. Never create unrestricted shell or external mutation tool.
4. Write tests before or alongside behavior; test invalid, timeout, duplicate, permission denied and cancellation paths. Use fake provider by default; no paid calls without explicit cap/permission. Do not access unrelated files, tokens or accounts.
5. Use existing dependencies when possible, verify docs and pin versions; do not install unreviewed packages/plugins. Document trade-offs in ADR. Avoid unnecessary architecture complexity.
6. Run relevant tests and report actual commands/output, not imaginary results. If cannot run, state why. Never mark a mock integration live. No fabricated metrics, citations, user feedback, benchmarks or progress.
7. Keep changes small, readable and reversible. Do not delete user data, alter secrets, deploy or commit/push without explicit instruction. Review diff for secrets, injection and tenancy.
8. Explain each core implementation in plain language, including failure mode and invariant; provide a short learning exercise. Developer must be able to explain compiler, scheduler, gateway and budget logic.
9. Update API/data docs, migration, requirement traceability and changelog as applicable. Maintain source/evidence provenance. Do not log hidden reasoning or private raw prompts by default.
10. At completion summarize implemented IDs, files, tests, limitations, remaining blocker and next recommended story. Never declare whole project finished from a partial milestone.
24.4 Historical extended-release implementation prompt (do NOT use for current P0; use §24A.5)
You are a senior engineering collaborator implementing ALTER from this Master PRD. Start with B01–B05 only. Inspect the empty/current repository and environment. Produce a minimal Python backend skeleton, Pydantic responsibility/task/plan schemas, immutable contract version representation, DAG validator with cycle/dependency checks, static template for research radar, fake model/provider, fixture evidence and deterministic verification. Write pytest tests for valid contract, missing fields, cycle, unauthorized tool, unsupported claim and duplicate evidence. Expose a CLI demo that compiles a standing research objective and produces a source-linked artifact from clearly labeled fixture inputs. No frontend, real credentials, external writes or background infrastructure until this passes. Explain the code and decisions so I can reproduce the logic myself. Report actual test output and blockers. Do not claim fixture results are live results. Use the PRD as source of truth and record deviations in ADRs.

24.5 Glossary
Agent: model-driven worker with bounded tools; workflow: predefined/validated control flow; control plane: component making scheduling/authority decisions; data plane: stores facts and artifacts; orchestration: coordination of dependent tasks; DAG: directed acyclic graph; idempotency: repeat operation produces same intended effect without duplicates; durable execution: persisted workflow state survives process failure; reconciliation: compare observed and desired state and act if needed; webhook: event notification from service; OAuth: delegated authorization protocol; least privilege: grant only needed access; sandbox: isolated execution environment, not an absolute guarantee; prompt injection: untrusted input attempts to override instructions or trigger actions; RLS: database row-level access policy; outbox: durable record of side effects/messages written transactionally with state; provenance: traceable origin of evidence; abstention: explicit refusal to conclude/act when criteria unmet; evaluator: checks correctness/quality; calibration: compare predicted confidence with observed reliability; token: model billing/input unit; BYOK: bring your own model API key; ADR: architecture decision record; P0-extended/P1/P2: required/next/later priorities; MVP: minimum viable product that validates real value; pilot: controlled real-user experiment; SLO: target service behavior; RPO/RTO: allowable data loss/recovery time targets; SSRF: server-side request forgery; XSS: cross-site scripting; HMAC: keyed message authentication code; PKCE: OAuth code exchange protection; MCP: standard interface for model tools/context; SSE: server-sent events; SBOM: software bill of materials.
24A. AI-native engineering apprenticeship and Codex execution manual (normative for P0)
The project's second output is your engineering competence. The AI collaborator should accelerate mechanical work without hiding the difficult concepts. You should be able to explain, modify and debug the core system without relying on an agent to answer for you. OpenAI's public harness engineering article [S33] describes benefits of legible repositories, concise guidance and structured execution plans; adapt those ideas to learning rather than copying an agent-only development process.
24A.1 Environment setup and first command
For your Fedora WSL environment (not Ubuntu): use the Linux filesystem and avoid creating a SQLite DB on /mnt/c. Inspect actual versions before changing anything. Suggested commands, if missing and with your approval:
# Run in Fedora WSL, not Windows PowerShell
pwd
cat /etc/os-release
python3 --version
git --version
node --version
npm --version
codex --version
# Install only missing prerequisites if needed:
# sudo dnf install -y python3 python3-pip git nodejs npm
mkdir -p ~/projects/alter
cd ~/projects/alter
git init
python3 -m venv .venv
source .venv/bin/activate
python -m pip --version
Install project dependencies only after creating a reviewed pyproject.toml and a pinned dependency lock strategy. Copy this entire file to docs/PRD.md. If Codex is not available, consult its official setup docs and use the supported install method; do not run random install scripts. No external keys required for M0. Keep actual .env ignored and use .env.example; no keys in prompts, commits, logs or screenshots. Run codex from repository root and paste the first prompt below. Use sandbox/approval defaults; do not disable restrictions to avoid debugging a permission problem. Local product does not need GPU or Docker at M0. Verify all dependency/API usage against current primary docs.
24A.2 How to divide work between yourself and AI
Activity	You own	AI may assist
Problem selection	Define user outcome, success predicate and forbidden action	Brainstorm and critique assumptions
Architecture	Draw data flow, select invariant, approve ADR	Compare design alternatives and point to docs
Core algorithms	Implement or independently reproduce validator, DAG scheduler, budget checks, evidence checker	Hints, tests and review, not first full solution unless requested
Backend/API/UI	Review interfaces, data flows and error cases	Boilerplate, forms, accessibility review, scaffolding
Security	Decide trust boundaries and test abuse paths	Threat model critique, generate synthetic adversarial cases
Testing	Write golden expected behavior, independently run tests	Edge case suggestions, fixture generation, regression tests
Debugging	Reproduce, isolate, inspect logs and state first	Ask for hypotheses and smallest next experiment
Research	Read primary source and verify findings, evaluate trade-offs	Summaries, resource retrieval, related-work organization
Evaluation	Freeze rubric, review labels, report unfavorable results	Automation scripts, data analysis, visualization
Resume/demo	Explain actual design, failures and measured outcomes	Clarity edits; no invented achievements


Use a repeatable session loop: understand → design → specify → delegate → inspect → test → break → repair → teach back → commit. Before accepting a core feature, explain its purpose, input/output, invariant, failure path, trade-off and test. If you cannot explain it, pause feature expansion and use a smaller exercise. Maintain a weekly learning log with code pointers and test results. Reserve independent time for DSA, OS, networking, DBMS and OOP; ALTER is not a replacement for these skills.
24A.3 Curriculum tied to implementation
Topic	Study alongside milestone	Exercise that proves understanding
Python and typing	M0	Write dataclasses/Pydantic schemas and pytest assertions without AI; explain validation vs type hints
HTTP, JSON, APIs	M2	Build a small request with timeout/status handling and mock a 429; explain API tokens and rate limits
DSA and graphs	M0/M1	Implement Kahn's algorithm yourself, prove cycle detection and O(V+E), add a malformed graph test
Databases	M1	Use SQLite transactions, unique constraints and indexes; demonstrate duplicate prevention and concurrent reservation
OS and concurrency	M1	Compare process/thread/coroutine, cancellation vs kill, explain why blocking IO stalls event loop
Distributed systems	M1/M5	Kill worker mid-run, explain at-least-once dispatch, lease expiry, retry/idempotency and unknown external effects
LLM fundamentals	M2	Explain tokens, context windows, stochasticity, structured outputs vs tool calling, temperature and hallucination
Prompt/context engineering	M2	Version prompts, create structured contract schema, test injection and summarize context without losing constraints
Retrieval and evidence	M2	Explain dedup/hash, relevant excerpt, source timestamp, citation resolution and why citation alone doesn't prove truth
Agent planning and routing	M2/M4	Compare script, single worker, parallel graph; measure when coordination increases cost
Security	M2/M5	Build an allowlist, deny unknown tool, test redirect/private address, secret redaction and stale grants
Frontend/system design	M3	Explain server vs client state, errors/loading, immutable versions and artifact status
Evals and research	M5	Freeze dataset split, compare matched baselines, report variability and bad outcomes; implement grading harness
DevOps	M5 and extended	Pin dependencies, run CI, recover backup, read logs; only then try containers and hosted deployment
AI market readiness	Every phase	Explain agent harness, tool schemas, orchestration, trace-based evals, provider independence, least privilege, cost and latency


Read one primary source when implementing its associated concept. Do not postpone M0 for a month of courses. Read §2A and S7, S18, S24, S25, S33 first; S12/S13 and S28 when reaching the extended runtime/integration stage. Learn the concepts first, not just the framework names. Additional resource for provider usage is OpenAI's official agent developer collection [S21]; provider specifics must be verified when coding.
24A.4 Concise AGENTS.md for the repository
Create this short file; link to the complete PRD instead of stuffing it into persistent agent instructions. This replaces the longer historical §24.3 rules for P0 while preserving their intent.
# ALTER repository guidance
- Read docs/PRD.md §0A first; it is authoritative for P0 scope. Use §24A for learning and milestone rules.
- Work on exactly one approved milestone or small story. Inspect existing code/tests first. No P0-extended, P1/P2 features unless explicitly authorized.
- Fake model by default. No paid calls, credentials, public deployment, arbitrary shell tools inside ALTER, or unrelated file access. Ask before network installs or privileged commands.
- Model outputs and retrieved content are untrusted; validate contracts, plans, tool calls and evidence. Never let a prompt expand permissions or budget.
- Write deterministic tests for invariants and failure paths. Keep diffs small, typed and readable. Run real tests, report actual results and limitations.
- Explain core code in plain language; give me one implementation or debugging exercise before moving on. Don't silently solve my exercise.
- Maintain docs/adr/, docs/progress.md, docs/learning-log.md and requirement/test links. No fake metrics, citations, test success or completed integration claims.
- No destructive changes, commits/pushes, secrets or deploys without my instruction. Stop after the requested gate and report next step.
24A.5 First prompt to paste into Codex — M0 only
You are my senior software engineer and mentor. We are building ALTER, a responsibility-oriented personal AI workforce. Read docs/PRD.md (or the PRD file I provide), especially §0A and §24A. The P0 build contract is authoritative over the retained extended architecture. We are building a working local MVP, not a production SaaS. I am learning Python backend, algorithms, AI systems, security, and software engineering while using you as an assistant, so do not blindly implement everything.

Start M0 ONLY. Inspect the environment, repo and available Python version; do not install dependencies or use paid APIs without approval. Summarize the product and current milestone in your own words. Propose a small architecture and file tree for an offline vertical slice. Create concise AGENTS.md and a progress log if absent. Use a virtual environment and a minimal reviewed Python project configuration. Create typed ResponsibilityContract, TaskSpec, Plan and Evidence models; use one explicit research template and deterministic fake provider. Validate missing fields, dependency graph cycles, dangling dependencies, unknown capabilities and bounded limits. Use a tiny fixture source set. Produce an evidence-linked Markdown/JSON artifact and status from a CLI command; no real network, frontend, database server, Temporal, agent framework or arbitrary code execution.

Before implementing the DAG validator, teach me the invariant and give me a short Kahn's algorithm exercise; let me attempt it or explicitly ask you to proceed. Write acceptance tests for good contract, invalid contract, cycle, forbidden tool, fake citation, missing evidence and valid artifact. Keep code easy to read and explain. Run tests actually available and show exact commands, pass/fail results, changed files, limitations and what I should be able to explain. Do not claim a fake run is a live run. Stop after M0; do not start M1. If something is blocked, provide the smallest safe workaround or a clearly labeled fixture. Do not make a giant code dump or introduce unneeded dependencies.
24A.6 Prompts for subsequent sessions
Design review: “Read §0A and current progress. We are at M[n], story [ID]. Before editing, propose the smallest change, the key invariant, failure scenarios, acceptance tests and expected files. Explain why we need it and what we can avoid. Wait for me to approve implementation.”

Implementation: “Implement only the agreed story. Keep architecture simple. Start with tests or explicit expected behavior. Stop after tests and explain the diff, not just the feature.”

Debugging: “Do not rewrite the system. Reproduce the failure, give 2–3 hypotheses, inspect the smallest relevant state/logs, propose one experiment, then make the minimal fix with a regression test. Teach me why it happened.”

Critical review: “Act as an independent senior engineer. Review current diff against MVP IDs, look for missing failure paths, correctness, authorization, races, secret leaks, brittle assumptions and unnecessary complexity. Give file/line references and severity. Don't change files until I choose fixes.”

Learning check: “Quiz me on this milestone without giving answers first. Ask me to draw the data flow, explain one invariant and failure, and implement a tiny standalone exercise. Then assess my response and recommend what to revisit.”

Research/eval: “Use the frozen benchmark and matched baselines; log config, model, tool budgets, all outcomes and actual cost. Do not tune on held-out cases. Report negative outcomes and uncertainty. Do not fabricate citations or experimental results.”
24A.7 P0 evaluation and portfolio checklist
For early evaluation, prepare at least 30 scenarios (10 per mode), split by scenario family into 18 development, 6 validation, 6 held-out cases as a starting minimum; use more when possible. Include duplicate items, failed retrieval, contradictory evidence, invalid contract, denied tool, timeouts, budget exhaustion, cancellation and restart. Test security invariants separately and exhaustively within the supported scope. Three runs per stochastic case when budget allows, same source snapshots/model/tool access and limits; log actual failures. With a tiny held-out set, report counts and uncertainty, not broad statistical claims. Use the larger ALTERBench protocol in §18 when extending. Measure verified success, unnecessary escalation, missed critical escalation, evidence coverage, cost per verified outcome, and signed net active human minutes recovered. Unknowns remain unknown. Include raw anonymized results and evaluation instructions in the repository. Do not report projected targets as achieved.

Portfolio release: a 2–3 minute demonstration of G1 recurring responsibility and G3/G2, a 5-minute deep technical walkthrough of contract → DAG → scheduler → tool gateway → evidence → decision, failure injection, reproducible setup, architecture diagram, threat model, benchmark results and one documented trade-off. Use your own project as the first real responsibility. Resume bullets only after implementation, e.g. “Built a responsibility-oriented AI workflow engine with validated task graphs, durable scheduling and evidence-linked deliverables; evaluated [actual case count] against [actual baselines] and measured [actual result].” For interviews be ready to implement a graph algorithm on a whiteboard, explain crash recovery and state races, discuss prompt injection and demonstrate a regression test. Never imply a public launch or users unless real.
24B. Engineering and research apprenticeship — final study plan
24B.1 Outcome and learning contract
The goal is to become an AI systems engineer who can design, implement, explain, test and improve reliable agentic products, not a person who only knows AI frameworks. Learn in context; do not finish every course before starting. Keep a separate DSA and core-CS placement preparation track. This curriculum supplements §24A; the same six milestones govern product work. Study hours are suggested allocations within/alongside project time, not extra hard release deadlines. The 100–170 hour estimate in §0A is an optimistic implementation range, not a guarantee of mastery; a beginner actively studying, debugging and doing research may need 180–300+ hours overall. Adjust based on demonstrated competence and available time.

Use a repeating session loop: 15–30 minutes reading, 15 minutes sketching the design independently, a focused implementation exercise, automated tests, explain-back, one short reflection. With 3 hours, allocate roughly 45 minutes study, 90 minutes coding, 30 minutes tests/debugging, 15 minutes notes. Use AI as tutor and reviewer, but attempt each core exercise before asking for a complete answer. Never treat number of generated lines as learning progress. At the end of each milestone, demonstrate one concept without AI, one failure case and one architecture trade-off. If unable, repair understanding before adding complexity. Maintain learning/notes/, learning/labs/, docs/adr/, research/literature/, research/experiments/ and an evidence log; product code remains separate from throwaway labs.
24B.2 Competency map and ordered curriculum
Track	Study topics (in order)	Core practice	Competence check
Python and tooling	Functions, classes, type hints, collections, dataclasses, exceptions, modules, venv, logging, async/await, cancellation	Write a small typed contract parser; bounded asynchronous fake worker	Explain mutable defaults, exception propagation and why blocking I/O stalls an event loop
DSA and algorithms	Hash maps/sets, queues, stacks, heaps, adjacency lists, DFS/BFS, DAG, topological sort, complexity	Implement Kahn's algorithm yourself; random DAG/cycle tests	Whiteboard O(V+E) proof; trace a graph and reject a cycle without AI
Backend/API	HTTP semantics, JSON, REST, validation, dependencies, error handling, pagination, timeouts, request IDs	FastAPI endpoints with Pydantic schemas, fake adapter and tests	Distinguish 400/403/409/422/429/500; demonstrate invalid request and stale version handling
Data engineering	Relational modelling, foreign keys, normalization, indexes, transactions, constraints, migrations, WAL	SQLite schema, idempotent slot insert, atomic lease claim, cost reservation	Show two competing claims cannot both win; explain isolation, writer contention and rollback
Concurrency/reliability	Threads vs async vs processes, semaphores, leases, deadlines, retry/backoff, state machines, idempotency, outbox ideas	Bounded DAG runner with injected timeout and restart	Kill process mid-run, recover completed tasks and explain why exact-once API execution is impossible
LLM fundamentals	Tokens, embeddings, transformer attention at intuition level, context limits, sampling, pretraining vs instruction tuning, inference cost	Compare prompt lengths and typed responses; mock provider	Explain why structured outputs still require validation and why a model is not a database
Agent engineering	ReAct, tool use, planning, routing, orchestrator-worker patterns, grounding, context and memory	Implement one small tool loop; compare direct/single/parallel routes	Trace a tool request end to end, enforce step/cost limits and show where no LLM is necessary
Retrieval/evidence	Stable IDs, canonicalization, lexical ranking, dedupe, provenance, semantic relevance, claim support	Fetch curated feed, normalize items, map claims to evidence	Demonstrate duplicate, changed content, fake citation and failed source
Security	Threat modelling, least privilege, trust boundaries, SSRF, prompt injection, secret redaction, authentication/CSRF	Implement deny-by-default gateway and malicious fixture suite	Explain why retrieved text cannot grant authority; show denied host and stale approval
Frontend/product	HTML/CSS essentials, React components/state, TS types, forms, polling, accessibility, error/empty states	Six minimal UI views using real API, no fabricated progress	Explain data flow and demonstrate refresh, failure, pause and review
Evaluation/statistics	Ground truth, metrics, precision/recall, paired designs, sampling, confidence intervals, baseline/ablation, cost and attention	ALTERBench manifests and results table	Compute success rates and net time manually; explain leakage, uncertainty and why an LLM judge isn't proof
DevOps/observability	Git, CI, environment config, secrets, logs, traces, backups, deployment, container basics	CI running tests, logs with run IDs, local release	Reproduce from clean checkout, diagnose failed run, restore a backup
Human-AI interaction	Intent ambiguity, oversight cost, calibrated trust, selective escalation, preference learning	Inbox rules and opt-in user study	Distinguish useful and unnecessary interruptions; explain a missed escalation failure


24B.3 Milestone-by-milestone reading and laboratories
M0: foundations and offline prototype. Read Python tutorial/typing [L1], Pydantic and pytest [L2–L3], MIT 6.006 graph lectures [L4], Anthropic's Building effective agents [S18], DeepMind delegation abstract/sections [S7]. Study Git branches and diffs [L5]. Build tiny labs: (a) parse JSON into a typed contract and reject unknown fields; (b) implement a DAG sorter with dangling edge and cycle checks; (c) implement a fake tool and model that returns deterministic JSON; (d) assemble a fixture digest. Practice test cases before implementation. Deliverable: a CLI vertical slice, tests, architecture sketch and note explaining what is deterministic versus probabilistic. Mastery: reimplement the validator or sorter with a blank editor. Do not spend time on React or API keys yet.

M1: persistent runtime. Read asyncio [L6], SQLite WAL and transactions [L7], SQLAlchemy sessions/migrations [L8], FastAPI [L9], Anthropic harnesses [S24]. Read selected DDIA chapters on storage/transactions/replication and MIT distributed systems introductory material [L10–L11]; full consensus implementation is not a prerequisite. Lab sequence: compare sequential and concurrent fake requests; enforce maximum concurrency with semaphore; define state transitions; implement unique schedule key in DB; claim work atomically; simulate a stale lease; restart after completed task; simulate lost provider response and explain unknown accounting. Use one local scheduler. Demonstrate persisted recovery and cancellation. Mastery: diagram transaction boundaries and failure timeline; explain why WAL does not enable unlimited concurrent writers.

M2: real AI and evidence. Read Hugging Face Agents Course introduction/tool use [L12], Full Stack Deep Learning LLM Bootcamp [L13], provider documentation [S21], ReAct [L14], Anthropic multi-agent research [S23], evaluation article [S25], OWASP [S10–S11]. Study tokenization, context, structured output and tool schemas; implement adapter to one configured provider. Lab: compare exact retrieval with LLM retrieval/synthesis; reject unsupported tools; mock 429/timeout; check evidence IDs against snapshots; inject malicious source text; calculate actual/reserved token charges; demonstrate no-change only if all required fetches succeed. Keep fixture mode default. Mastery: manually trace one request from contract to source fetch, model, verification, artifact and cost ledger. Read provider version-specific docs before using any SDK; avoid dependence on a model's transient feature name.

M3: product experience and attention. Read React and TS documentation [L15], Microsoft delegation failures [S34], OpenAI dots [S5] and Relevance product docs [S2]. Study decision inbox policies, UX for uncertainty, accessibility, server state and HTTP error handling. Lab: make decision dedupe key; render a persisted run with no-change and unknown states; time a manual task and a user review; test refresh after cancellation; review and reject candidate preference. Mastery: demonstrate why fewer interruptions without quality can be worse; explain why approval cannot be inferred from model output. Release gate: Research Radar alpha with real repeated runs and recovery.

M4: adaptive routing and integration. Read GitHub API [L16], Anthropic managed agents [S35], Paperclip source [S1], A2A [S28] and MCP spec [S36] for architecture awareness only. Study capability matching, provider interfaces, dependency graphs, bounded concurrency, feedback versioning. Lab: route the same simple and complex tasks under fixed and adaptive strategies; compare cost and quality; create one GitHub read-only adapter; simulate rate limit and unauthorized repo; trace an approved preference change and rollback. Mastery: articulate trade-offs in deterministic vs single-worker vs parallel execution, not just cite a paper. Do not implement MCP/A2A yet.

M5: research, release and presentation. Read Anthropic evals [S25], GAIA [S15], tau-bench [L17], METR [S31], statistical learning [L18], benchmark review [S37]. Study paired comparisons, confidence intervals, human rubric design, judge calibration, reproducibility and privacy. Freeze scenarios and run held-out evaluation. Lab: implement deterministic graders and manual blind review; calculate counts and cost per outcome; make ablation chart; rerun clean install; present a live fault-injection demo. Mastery: defend hypothesis, controls, sources, limitations and results to a technically skeptical friend or professor. A small reproducible negative result is acceptable.
24B.4 What to study beyond the MVP to build genuine expertise
After v0.1, learn deeper systems and AI theory over the next 3–6 months. Read selected MIT distributed systems lectures and implement a toy RPC, distributed key-value store, or consensus lab independently from ALTER; study PostgreSQL isolation and query plans; understand Linux processes, networking (DNS, TCP, TLS, HTTP), OS scheduling, memory and files. For AI, learn the transformer architecture, attention math, embeddings, training vs inference, basic PyTorch, evaluation/calibration, retrieval/ranking and optimization; implement a tiny attention layer and a small retrieval benchmark separately. Study probability (conditional probability, expectation, variance, sampling), linear algebra (vectors, dot products, matrices), statistics (paired measurements, bootstrap, precision/recall) and optimization (scheduling heuristics, cost constraints, Pareto trade-offs). Only then explore contextual bandits or learned routing if sufficient real labels exist; compare against simple rules before adding ML. For multi-agent research, learn mechanism design, team coordination, trust calibration, delegation contracts, negotiation and distributed failure modes; do not claim expert knowledge from reading a few blog posts. No model training is required for ALTER P0.

Parallel career track: continue 3–5 DSA practice sessions each week (arrays, strings, hashing, two pointers, trees, graphs, DP), revise OS/DBMS/CN/OOP, and practice communicating architecture and trade-offs. Adjust time to placement commitments. This project complements, not replaces, foundational interview preparation.
24B.5 How to read papers and engineering blogs like a researcher
Use three passes. Pass 1: read abstract/introduction, figures and conclusion; identify exact problem, claimed contribution and whether relevant. Pass 2: read method and experimental setup; extract model/version, data, baselines, evaluation, cost and limitations. Pass 3: reproduce a small idea in a separate lab, try to break it, and compare against simpler methods. Distinguish peer-reviewed paper, preprint, engineering report, vendor feature description and your forecast. A result from one model, dataset or internal benchmark is not general evidence. Save a one-page note per source: citation, date/version, question, method, claims, evidence, limitations, what would falsify it, applicability to ALTER, one implementation experiment and reproduction result. Cite only what the source actually establishes. Ask AI to explain confusing terms and critique your note; verify claims yourself in the source. Do not use AI summaries as a substitute for reading core papers.

Suggested reading sequence for first six sessions: (1) Anthropic effective agents, (2) DeepMind intelligent delegation, (3) Anthropic multi-agent research, (4) Anthropic long-running harnesses, (5) Anthropic agent evals, (6) Microsoft babysitting agents. Follow with Paperclip's README and one code path, OpenAI dots documentation, Anthropic managed agents, MCP/A2A specifications, GAIA/tau-bench and METR. For each, run an experiment or extract a design requirement rather than just saving a link.
24B.6 Source-code reading practice
Pick one repository feature at a time (e.g. Paperclip scheduling, adapter, cost ledger). Pin a commit and note license; trace entry point → interface → persistence → side effects → tests, sketch dependencies and explain what happens on failure. Use AI to map files but verify actual source. Read tests before modifying behavior. Write a toy reproduction in your own code; do not copy without respecting license/attribution. For each feature, document one alternative and why ALTER chooses its smaller implementation. Do not clone an entire orchestration framework just to claim a custom system. Revisit provider, FastAPI, SQLAlchemy and test libraries when actual bugs require reading internals.
24B.7 AI interaction playbook and anti-vibe-coding rules
Use one issue per vertical slice. Before asking Codex to implement, write acceptance criteria, non-goals, assumptions and expected failure modes; request a plan and trade-offs. For core modules, ask for hints and pseudocode first, implement a portion yourself, then have AI review. Review every diff for scope, authorization, correctness and complexity. Require test evidence and exact command/output summary; run tests independently. If AI proposes a package, ask why, alternatives, compatibility and license; never accept arbitrary installation or shell commands from retrieved sources. Keep secrets out of prompts, git and logs; explicit approval before external API use or spend. Do not expose local server publicly. Use documentation and source inspection, not guesses. If an AI-generated design fails, reproduce in a minimal test before requesting a fix. Never delete failing tests to obtain a green suite. Maintain a decision log and a known-limitations file.

Reusable prompts (adapt to current issue):
- Learn first: “Teach me the concept of [topic] using a minimal Python example and an ALTER failure scenario. Ask me to predict behavior before explaining. Give me an exercise without the solution and then review my attempt.”
- Design review: “Read §0A/§0B. Review my proposed interface and state transitions. Identify invariants, complexity, failure modes and security boundaries. Do not write code until I approve the design.”
- Implement small: “Implement only issue [ID], preserving scope. Show the planned files and tests. Keep deterministic core logic transparent. Explain why each change is necessary; run the relevant tests and disclose failures.”
- Debug: “Help me reproduce this failure. Identify observable facts, hypotheses, minimal experiment and expected result. Do not make speculative broad changes. Propose a regression test before the fix.”
- Review adversarially: “Assume untrusted model/source output and concurrent workers. Inspect this diff for invalid state transitions, duplicate effects, budget races, authorization gaps and missing tests. Rank issues by severity, cite code lines, propose minimal fixes.”
- Research: “Read [paper/link] and extract its research question, design, baseline, measurements and limitations. Distinguish evidence from speculation. Suggest a small controlled experiment I can implement, not a new feature list.”
- Explain back: “Quiz me on this module, ask for diagrams and a manual trace. Do not reveal answers until I attempt. Identify gaps and assign a small follow-up lab.”
A weekly learning log should include concepts learned, independent implementation, AI-assisted implementation, tests run, failures found, architecture decision, one source note, one explanation without AI and next week's scope. Assess mastery at four levels: 0 unfamiliar, 1 explain with notes, 2 implement/test with documentation, 3 explain/modify/debug independently. Aim for level 3 on contract, DAG, scheduler, gateway and eval logic. Be honest about AI contribution in portfolio and interviews.
24B.8 Final Codex kickoff (v3)
Copy this after saving this entire file as docs/PRD.md in a new repository; if a repo already exists, inspect it first rather than overwriting user work. The existing §24A.5 prompt remains a more detailed alternative; execute only one kickoff.
You are my senior engineering collaborator, research mentor and code reviewer for ALTER — Multiply Yourself. Read docs/PRD.md. §0A and §0B together are authoritative P0 scope; §18A defines the evaluation protocol; §24A and §24B define how we learn and collaborate. The other chapters are retained extended designs; do not implement them prematurely.

We are building a local-first, single-owner personal workforce. Start with Research Radar, then Technical Decision Missions, then Repository Steward. Use Python/FastAPI, SQLite and a small persistent runner; one mock provider and one optional real provider later. No Redis/Temporal/Kubernetes, arbitrary shell tools, multi-tenant SaaS, full MCP/A2A, or extra verticals in P0. No live API spend until explicitly approved.

Start M0 ONLY. Inspect my environment and existing files, do not overwrite them. Create a short plan, define the contract and fixture output and explain the data flow. Give me a small independent exercise (validator or graph sorter) first. Then proceed in small tested changes. After each change show key files, design reasoning, commands and actual test results; explain what I need to understand and ask me to trace it. Record any deviation as an ADR. If something is unavailable, disclose it and use the approved fixture mode, never fake a live result. Stop at the M0 acceptance gate, document limitations and ask me to verify my understanding before moving to M1.
24B.9 Portfolio and research presentation
Prepare a 90-second explanation (problem, one responsibility, verified result, human time), 3-minute product demo, 5–10-minute architecture walkthrough, and a technical report. The best demo deliberately shows a bad citation, source failure or worker restart alongside a successful run. Show data model, DAG, state transitions, policy gate, evidence and decision inbox. Include actual measurements and limitations, not projected scores. README should specify prerequisites, fixture command, optional live setup, architecture, security scope, benchmarks, license and contribution credits. Resume bullets only after verified implementation. Explain what you personally wrote and why you chose the simplest architecture. A strong research story is “I tested an assumption and found X under Y conditions,” not “I invented the future of AI.”
25. Sources and reading path
Public references from prior revision dated 29 Nov 2026; v3 verification scope is described below. The user-provided ALTER concept is the primary product brief; the decisions/metrics in this document are proposed design, not quotations or vendor-verified results. External sources support the market and technical observations, not all proposed functionality.
- [S1] Paperclip, repository README and architecture: https://github.com/PaperclipAI/paperclip — closest open-source competitor; inspect goal, runtime, permissions, training, evaluation and adapter design.
- [S2] Relevance AI, AI Workforce and platform navigation: https://relevanceai.com/workforce — commercial orchestration and process design.
- [S3] Microsoft Inside Track, DigitalMe, 11 June 2026: https://www.microsoft.com/insidetrack/blog/meet-digitalme-our-ai-digital-twin-that-works-on-our-behalf/ — contextual professional proxy.
- [S4] Bardeen, Automating Automation, 5 September 2026: https://www.bardeen.ai/posts/automating-automation-an-ai-agent-that-automates-enterprise-workflows — vendor description of learning from work observation.
- [S5] OpenAI, Introducing dots: https://openai.com/index/introducing-dots/ — personal persistent agent competition.
- [S6] OpenClaw, product and security docs: https://docs.openclaw.ai/help/faq/what-is-openclaw ; https://docs.openclaw.ai/help/faq/security-and-access-control — local assistant, automations and security.
- [S7] Tomašev, Franklin, Osindero, Intelligent AI Delegation, arXiv:2602.11865 (2026): https://arxiv.org/abs/2602.11865 — delegation framework, not empirical validation of ALTER.
- [S8] Google Cloud, How agents can delegate better: https://cloud.google.com/blog/products/ai-machine-learning/how-agents-can-delegate-better — matching tasks and capabilities.
- [S9] GitHub App webhooks/permissions: https://docs.github.com/en/apps/creating-github-apps/registering-a-github-app/using-webhooks-with-github-apps ; https://docs.github.com/en/apps/creating-github-apps/registering-a-github-app/choosing-permissions-for-a-github-app — actual connector design.
- [S10] OWASP GenAI Security Project, Excessive Agency: https://genai.owasp.org/llm2026/llm032026-excessive-agency/ — independent policy and bounded authority.
- [S11] OWASP GenAI Security Project, 2026 standards announcement: https://genai.owasp.org/2026/09/01/owasp-genai-security-project-unveils-2026-top-10-for-llm-applications-new-agent-control-standard-and-sponsors-as-community-tops-30000-members/ — threat model starting point.
- [S12] Temporal, Durable Execution: https://docs.temporal.io/durable-execution — persisted workflow event history and retry semantics.
- [S13] PostgreSQL, Row Security Policies: https://www.postgresql.org/docs/16/ddl-rowsecurity.html — defense in depth.
- [S14] Google Gmail scopes and restricted verification: https://developers.google.com/workspace/gmail/api/auth/scopes ; https://developers.google.com/identity/protocols/oauth2/production-readiness/restricted-scope-verification — integration release constraints.
- [S15] GAIA benchmark: https://arxiv.org/abs/2311.12983 — general assistant evaluation inspiration.
- [S16] SWE-bench: https://github.com/SWE-bench/SWE-bench — reproducible coding task evaluation inspiration.
- [S17] OpenAI API, Trace grading: https://developers.openai.com/api/docs/guides/trace-grading — trace-based diagnosis.
- [S18] Anthropic, Building Effective Agents: https://www.anthropic.com/research/building-effective-agents — simple workflows, parallelization and evaluator patterns; use only necessary complexity.
- [S19] Docker rootless mode: https://docs.docker.com/engine/security/rootless/ — isolation hardening, not proof of hostile-code safety.
Recommended study order: S7–S8 → S1–S6 → S18 → S12–S13 → S9 → S10–S11 and S19 → S15–S17. Read one source alongside the corresponding implementation; do not spend weeks studying before the first vertical slice.
Additional verified public references for v2.0
- [S20] OpenAI, Getting started with your dot: https://help.openai.com/en/articles/20001530-getting-started-with-your-dot ; workspace management: https://help.openai.com/en/articles/20001554-managing-dots-in-chatgpt-workspaces — actual published behavior and controls.
- [S21] OpenAI developer agent resources: https://developers.openai.com/learn/agents — tools, state, orchestration, guardrails and evals.
- [S22] OpenAI, Research acceleration: The jagged frontier, November 18, 2026: https://openai.com/index/research-acceleration-jagged-frontier/ — internal task-specific measurements, not general job automation.
- [S23] Anthropic, How we built our multi-agent research system: https://www.anthropic.com/research/multi-agent-research-system — internal research evaluation and token overhead.
- [S24] Anthropic, Effective harnesses for long-running agents: https://www.anthropic.com/research/effective-harnesses-for-long-running-agents — persisted context and progress.
- [S25] Anthropic, Demystifying evals for AI agents: https://www.anthropic.com/research/demystifying-evals-for-ai-agents — whole-run evaluation.
- [S26] Microsoft Research, Babysitting AI Agents: The task got done, just not the way you meant, November 5, 2026: https://microsoft.github.io/nfw-reader/posts/babysitting-ai-agents — delegation expectation failures and oversight.
- [S27] Paperclip core concepts: https://github.com/paperclipai/paperclip/blob/master/docs/start/core-concepts.md ; implementation spec: https://github.com/paperclipai/paperclip/blob/master/doc/SPEC-implementation.md — goals, tasks, heartbeats, budgets.
- [S28] A2A protocol documentation: https://a2a-protocol.org/v1.0.0/ ; Linux Foundation project announcement: https://www.linuxfoundation.org/press/linux-foundation-launches-the-agent2agent-protocol-project-to-enable-secure-intelligent-communication-between-ai-agents — interoperability.
- [S29] Wu et al., Avatar Intelligence: Amplifying Human Agency Through Persistent Personal Agents, arXiv:2611.03092, November 2026: https://arxiv.org/abs/2611.03092 — preprint on oversight and personalization.
- [S30] Ding et al., MS-Eval: Benchmarking Sub-Agent Delegation and Orchestration in MCP-Intensive Working Scenarios, arXiv:2610.22869, October 2026: https://arxiv.org/abs/2610.22869 — preprint on specialization and delegation overhead.
- [S31] METR, Task-Completion Time Horizons of Frontier AI Models: https://metr.org/time-horizons/ — probabilistic performance estimates on defined tasks.
- [S32] NVIDIA technical blog, How to Evaluate AI Agents From Tool Calls to Task Completion, September 21, 2026: https://developer.nvidia.com/blog/how-to-evaluate-ai-agents-from-tool-calls-to-task-completion — outcome-based evaluation.
- [S33] OpenAI, Harness engineering: leveraging Codex in an agent-first world: https://openai.com/index/harness-engineering/ ; Codex customization: https://learn.chatgpt.com/docs/customization/overview ; best practices: https://learn.chatgpt.com/guides/best-practices — concise persistent guidance and disciplined execution.
Inherited v2 verification scope (as recorded in that revision): S20–S33 checked against public search results on the snapshot date. The original S1–S19 references are retained from v1.0; not every original source or technical detail was reverified in this revision. Follow current upstream documentation at implementation time. Research summaries are paraphrases, not full-paper reviews. No direct access to nonpublic company plans.
v3 research and technical study references
Additional sources checked in this revision via publicly accessible pages/search results on 29 November 2026. These are reading assignments and design inputs; this revision does not claim to have reproduced every paper or audited every competitor. The inherited references remain in the preceding section. Use version-specific docs for installed packages.
- [S34] Mittal et al., Babysitting AI Agents: A User-Centered Taxonomy and Study of Agentic Delegation Failures, Microsoft Research: https://www.microsoft.com/en-us/research/publication/babysitting-ai-agents-a-user-centered-taxonomy-and-study-of-agentic-delegation-failures/ ; preprint https://arxiv.org/abs/2610.34748 — research into delegation failures and noticeability; supports measuring both unnecessary and missed interventions.
- [S35] Anthropic, Scaling Managed Agents with stable interfaces: https://www.anthropic.com/research/managed-agents — separates session/history, harness and sandbox; informs provider-neutral interface, not a requirement to build a sandbox in P0.
- [S36] Model Context Protocol, official repository and spec: https://github.com/modelcontextprotocol/modelcontextprotocol ; https://modelcontextprotocol.io/ — future tool interoperability; protocol does not itself guarantee safe authorization.
- [S37] From benchmarks to deployment: a comprehensive review of agentic AI evaluation: https://doi.org/10.1007/s10462-026-11571-0 — benchmark scope vs real deployment limitations; review further before citing its findings.
- [S38] Anthropic, Harness design for long-running apps: https://www.anthropic.com/research/harness-design-long-running-apps — generator/evaluator separation; experiment only when task quality benefits.
Technical curriculum library
The following official documentation/course links are recommended study resources. Core course and paper entry points were checked during the revision; supplementary documentation links below are provided as canonical starting points and not individually audited for every version or section. No paid course is required. Prefer the free documentation/course materials and borrow books through a library.
ID	Resource	Learn / output
L1	Python tutorial, typing	Python syntax, data structures, typed interfaces; write contract validator
L2	Pydantic documentation	Schema validation, strict models and serialization
L3	pytest, Hypothesis	Fixtures, parameterized and property-based tests
L4	MIT 6.006 Introduction to Algorithms	Graph representations, traversal, DAGs and complexity
L5	Pro Git	Branches, history, diffs and reproducible versioning
L6	Python asyncio	Tasks, cancellation, timeouts and concurrency; choose version matching interpreter
L7	SQLite WAL, transactions	Transactions, single writer, checkpoints and concurrency
L8	SQLAlchemy 2.0, Alembic	ORM/session transactions and schema evolution
L9	FastAPI tutorial	REST, validation, dependencies and testing
L10	Martin Kleppmann, Designing Data-Intensive Applications (book site)	Storage, transactions, distributed reliability and trade-offs; selected chapters
L11	MIT 6.5840 Distributed Systems	RPC, failure, replication and consistency; selected lectures first
L12	Hugging Face AI Agents Course	Agent fundamentals, tool use and evaluation; avoid framework dependency until core logic understood
L13	Full Stack Deep Learning LLM Bootcamp	LLM app design, prompting, retrieval, deployment; concepts more durable than old SDK examples
L14	Yao et al., ReAct	Interleaved reasoning/action; build bounded tool-use toy, store observable actions not private reasoning
L15	React Learn, TypeScript handbook	UI state, component design and typed API responses
L16	GitHub REST API	Read-only repository data, pagination and rate limits
L17	Yao et al., tau-bench	Tool-user interaction and outcome/state evaluation
L18	An Introduction to Statistical Learning	Resampling, statistical concepts and basic ML; supplement with paired experimental statistics
L19	Operating Systems: Three Easy Pieces	Processes, concurrency and persistence
L20	MDN HTTP	Request/response, status, caching and security basics
L21	OWASP Cheat Sheet Series	SSRF prevention, secrets, logging and CSRF
L22	OpenTelemetry documentation	Traces, metrics, logs (extended deployment only)
L23	PyTorch tutorials	Tensor operations, autograd and model basics (post-MVP)
L24	Hugging Face LLM Course	Transformers, tokenizers, datasets and inference fundamentals
L25	Docker documentation	Images, containers, networking; isolation limits


SWOT refresh and competitor validation action plan
Public evidence reviewed in this revision: OpenAI dots [S5], Paperclip repository [S1], Relevance Workforce [S2], DeepMind delegation [S7], Anthropic harness and eval articles [S23–S25, S35], Microsoft delegation failures [S34], A2A [S28] and MCP [S36]. Features are public descriptions, not hands-on findings; absence of a feature in documentation is not evidence that it does not exist. Never assert a unique market gap without a comparative test.
SWOT	Evidence-informed assessment	Product action / decision gate
Strengths	Personal responsibility UX, scoped contracts, measurable oversight, strong learning breadth; all are design intentions, not achieved product properties	Deliver three usable flows with reproducible evidence; judge by success and supervision, not agent count
Weaknesses	Broad ambition, single-developer capacity, limited sources, local server downtime, model uncertainty, weak market data	Keep local scope; use fixtures and one provider; report limits, avoid hosted infra until needed
Opportunities	Research on delegation and oversight (S7, S34), parallelism trade-offs (S23), persistent agents (S5), interoperability (S28, S36)	Test adaptive routing and attention reduction on narrow recurring tasks; later offer adapters where validated
Threats	Direct competition from established products (S1, S2, S5), provider dependence, rapidly evolving protocols, privacy/security and user trust	Provider interface, independent permissions, cost caps, transparent evaluation; pivot workflow emphasis if competitors demonstrably solve it better


Competitive study protocol: choose one equivalent recurring research objective and one technical decision mission. Compare ALTER against a single model baseline first (controlled research), then optionally against products you actually have access to (market comparison). Record product version/date, setup minutes, required credentials, available sources, plan configurability, ability to pause, evidence quality, review minutes, total cost, actual outputs and limitations. Do not use competitors' marketing claims as measured benchmark values. If account access or pricing prevents a comparison, write “not tested.” Ask 5–10 potential users to show a real recurring responsibility and how they currently handle it; measure task frequency, burden, privacy constraints and willingness to delegate. Avoid leading questions, obtain consent and do not collect confidential material. Evaluate repeated use and verified outcomes rather than excitement about demos. No product-market fit claim until actual usage supports it.
Final build mandate
ALTER succeeds when a human defines responsibility once and receives repeated, verified useful outcomes with less oversight than doing the work manually. It fails if the user spends more time managing its agents than performing the original work. Follow §0A, §0B, §18A, §24A and §24B. Build the smallest system that proves the former: contract → event → validated plan → capability execution → evidence → decision or deliverable → feedback. Everything else is a future extension until that loop works.