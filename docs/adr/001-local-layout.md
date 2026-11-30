# 001 · One Windows checkout, Linux runtime state

Accepted for v0.1. The owner requested C:\Users\sudha\ALTER. Use that single checkout from Fedora WSL. Keep the virtual environment, database, WAL, and durable artifact objects in the Linux filesystem. A second synchronized checkout would introduce ambiguous ownership of edits. SQLite relies on local filesystem locking and shared-memory semantics. A cron service or a hosted worker is unnecessary for the approved local deployment.

The scheduler and CLI share one store. An explicit fixture snapshot keeps the full execution path reproducible offline. The live integration uses separate approved source modes. Persist mode, model attempts and evidence so a demo can be audited later.

