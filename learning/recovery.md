# What survives a crash?

Read `src/alter/store.py` from tick through enqueue. Write out the record for an interval due at 1000 with an interval of 60 when the process returns at 1190. Find the latest due slot. Identify where inserting that run and advancing the next due time happen in the same transaction. A retry sees the same unique key.

Follow `Worker.claim`, `execute`, and `finish` in `src/alter/worker.py`. Claim commits an owner token and expiry. Work runs outside that transaction. Completion updates only a row still leased to that owner. A stale worker cannot publish after another worker takes over. Independent tasks can overlap. Completed nodes are loaded from stored results. A contract's runs are serialized so a later poll sees committed history.

**Failure lab.** Run `python -m pytest -q tests/test_runtime.py -k process_death`. Find the two os._exit calls in the test subprocess. Predict the contents of the database and object directory after each exit. Explain why a unique database key alone cannot undo or deduplicate an external model call. A lost response leaves unknown usage and must stay visible.

**Interview question.** Why store by digest? After file rename but before database commit, a retry may find a complete unreferenced object. Matching bytes can be reused. The manifest remains the publication authority. The cost is additional reconciliation work and content hashing proportional to artifact size.

**Further reading.** [SQLite transactions](https://www.sqlite.org/lang_transaction.html) · [SQLite WAL](https://www.sqlite.org/wal.html) · [Alembic cookbook](https://alembic.sqlalchemy.org/en/latest/cookbook.html)

