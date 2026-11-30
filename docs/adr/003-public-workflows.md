# 003 · Narrow public integrations

Radar accepts curated arXiv RSS and a bounded recent-results Atom query. The first successful poll establishes a baseline. A contract may explicitly request a summary of its baseline inventory; those items are labeled as a baseline. Repository Steward reads only public metadata in a user-selected bounded window. It derives item links from the authorized repository and numeric IDs or validated SHAs. Anonymous reads preclude access to private repositories. Pagination is bounded by the declared window.

Technical Decision Mission's first live reference template compares locks for independent inventory writes in SQLite and PostgreSQL. Its rubric and the required documentation passages are explicit. Unavailable passages, an unsupported criterion, or a disagreement produce unknown cells or a decision. Extending the reference set requires another reviewed source and rubric. No performance benchmark is implied. General natural-language engineering investigations remain a limitation of this release candidate.

A sequential offline CLI makes the algorithm easy to learn. The durable worker runs independent source branches concurrently while respecting the configured limit. Both routes share the report checker.

