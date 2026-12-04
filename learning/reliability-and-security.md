# Reliability and security interview lab

Reproduce from the repository root in the Fedora venv. Use disposable state and the offline benchmark. For each topic, explain the invariant, demonstrate failure and distinguish the tested guarantee from what a remote provider or human evaluator can establish.

| Concept | Implementation and exercise | Interview question |
|---|---|---|
| Async I/O | api.py lifespan and middleware. Trace an async request while the scheduler thread waits. | Why should a blocking SQLite call stay out of an event loop? |
| Threads and processes | worker.py drain and test_reliability_benchmark.py crash cases. Compare thread-parallel claims to a child process exit. | Why do threads share failure fate while child-process crash replay can be isolated? |
| Races and deadlocks | store.py transaction and worker.py claim. Run the concurrency family and trace repeated enqueue attempts. | What race would appear if selecting and acquiring a lease used separate transactions? |
| State machines | worker.py claim and finish. Follow WAITING, RUNNING, BACKOFF and DONE, then contrast terminal run states. | How can an expired owner stop affecting future state? |
| Transaction isolation | store.py transaction and inspect. Compare a WAL snapshot read with serialized lease acquisition. | Why do attempt and artifact reads need one storage snapshot? |
| Worker queues | worker.py and domain.py. Trace predecessors, per-run caps and shared occupied work. | How does cap enforcement differ from merely starting three threads? |
| Durable execution | test_reliability_benchmark.py crash cut after rename. Inspect one attempt log before replay. | Which writes must commit together for safe resume? |
| Idempotency | store.py enqueue and worker.py publication. Submit the same request twice in the concurrency cases. | Does one durable artifact imply a network read happened exactly once? |
| Access control | domain.py, sources.py, quota.py. Trace the expiry case to denied claim or dispatch. | Where is the check a reranking model cannot bypass? |
| Threat modeling | docs/THREAT-MODEL.md. Classify the local owner, external source and local model daemon. | Which threat changes if the service is made reachable from another machine? |
| Prompt injection | provider.py and the injection matrix. Compare canary behavior with the real local-model probe. | Why does an accepted permutation still permit a lower-quality ranking? |
| LLM evaluation | research/alterbench/sufficient.py. Compare correct choice with exact cited evidence. | Which metric would hide unsupported conclusions? |
| Experimental design | research/reliability/README.md. Describe fixed grants, versioned inputs, matched model resources and independent labels. | Why should randomized presentation and time be separated from relevance labels? |
| Statistical uncertainty | Compare 20 canaries to real traffic. Calculate a Wilson interval under a hypothetical independence assumption, then explain why these variants are correlated. | Why is zero observed unauthorized actions not zero risk? |
| Observability | store.py run_metrics and docs/RELIABILITY-REPORT.md. Contrast an attempt span with wall time, CPU and human active time. | What can you infer from no completed model usage on a denied call? |

Primary reading: [Python asyncio](https://docs.python.org/3/library/asyncio.html), [Python executors](https://docs.python.org/3/library/concurrent.futures.html), [SQLite isolation](https://www.sqlite.org/isolation.html), [OWASP prompt injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) and [NIST proportion intervals](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm).

The single host and three-worker cap fit the product scope. Redis and distributed orchestration would add operational state and authority joins without a measured throughput requirement. Process isolation remains valuable for crash injection. Real-model relevancy remains a research question, so authorization, persistence and adjudication stay deterministic.
