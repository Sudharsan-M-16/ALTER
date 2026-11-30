# From a contract to a supported finding

Start at `src/alter/domain.py` with ResponsibilityContract and Plan. Python annotations help tools check a program. Pydantic checks data arriving at runtime. A string containing "3" is a different input from the integer 3 under this schema. An unrecognized capability never reaches the dispatch loop.

Trace two reads A and B, draft D, verifier V. D depends on A and B. V depends on D. Record the number of unfinished predecessors for each node. Only a node with zero unfinished predecessors is ready. Removing a ready node decrements each child's counter once. Every node is visited once and each edge is examined a constant number of times. Time and auxiliary space are O(V+E). If nodes remain after the queue empties, at least one unresolved dependency cycle exists. Check dangling IDs before this pass so malformed input has a distinct error.

**Exercise.** Implement this from scratch with a queue. Write expected outputs before coding. Test a disconnected graph containing a small cycle, then a graph with a missing predecessor. Compare your implementation to `Plan.ordered`. Run `python -m pytest -q tests/test_radar.py`.

**Trace.** `radar.collect` records an independently retrieved excerpt. `material` compares stable IDs and content hashes. The provider proposes claims. `verify` checks scope, required findings and exact excerpt support. Trace `fixtures/radar/unsupported-text/scenario.json` through those functions. Predict its status before running the CLI.

**Interview question.** Can an existing citation ID prove the sentence beside it? No. The ID identifies an observation. The quoted text, coverage and claim must still match. The current extractive rubric can check verbatim support. Broader semantic conclusions require independent review.

