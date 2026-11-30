# Trace a user's decision

Read `src/alter/templates.py`, the activation endpoint in `api.py`, and `attention.decide_preference`. Draft a Radar responsibility, inspect the version hash, and identify which fields determine source access, model egress and rendering style. Activate it and close the tab. Reopen it after a scheduled run and inspect the attempt trace. The scheduler belongs to the local server process.

Propose compact citations. Inspect the before/after record, reject a candidate, then approve a second candidate. The previous contract remains immutable. Run the new version and propose the inverse change. Compare hashes and check that grants did not expand. Exercise the same path with `tests/test_product.py` and the separate browser smoke script.

**Debugging exercise.** Two browser tabs open the same pending decision. Predict what happens after one tab resolves it, and what happens after a newer contract version is activated. Explain where the server checks this. Trace a cross-origin mutation and a request carrying a missing CSRF header.

**Interview question.** Why protect a loopback service? A browser can initiate requests from another origin. Host validation, origin checks and session-linked tokens protect the state-changing boundary. Local user account access remains part of the threat model.

