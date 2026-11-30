# ALTER — Multiply Yourself

A local, single-owner application for recurring research, technical decisions and repository updates. Each responsibility has a reviewed contract, bounded plan, evidence-linked deliverable and inspectable execution history. The current deployment allows **$0 per run, day and month**. See [current verification and open release gates](docs/PROGRESS.md).

## Run on Fedora WSL

From `/mnt/c/Users/sudha/ALTER`, using Python 3.12+ and Node 22.12+:

```bash
python3 -m venv ~/.local/share/alter-dev/venv
source ~/.local/share/alter-dev/venv/bin/activate
python -m pip install -r requirements.lock
python -m pip install --no-deps -e .
(cd frontend && npm ci --ignore-scripts --no-audit --no-fund && npm run build)
python -m pytest -q
python -m alter web
```

Open **http://127.0.0.1:8765**. Start with Setup → Research Radar → Compile draft. Inspect the contract, save it, then review and approve the saved version in Responsibilities. The scheduler runs as long as the local server is running. Closing the browser leaves it running. Stop the server with Ctrl+C. Persistent state lives in `~/.local/share/alter/state`. Use one server per state directory. Defaults require no keys or inference service.

For an explicitly approved local model, start the server with `python -m alter web --provider-config config/local-model.json`. The example selects an existing local Ollama model. Check locally with `ollama list`. ALTER never pulls models or falls back to a remote provider. See [zero-spend provider policy](docs/adr/002-zero-spend.md).

## Reproduce a deliverable

For a local model-assisted draft, run `python -m alter compile-local "Watch research papers on replication" --provider-config config/local-model.json`. The output is editable JSON. See docs/PROGRESS.md for the current daily pilot, research/alterbench/TIMING.md for the evaluation commands, and learning/research-engineering.md for the theory and experimental design walkthrough.

```bash
python -m alter run --case fixtures/radar/material-change --out artifacts/radar
python -m alter run --case fixtures/mission/inventory-choice --out artifacts/decision
python -m alter run --case fixtures/steward/project-updates --out artifacts/steward
python -m alter runtime --help
```

The CLI writes Markdown and JSON. Fixture sources are synthetic and explicitly labeled. Public runs require approved source scope and an expiring grant. The default decision demo covers a database locking criterion. Repository Steward covers the requested window of public issues, pull requests and commits. [Architecture](docs/ARCHITECTURE.md) · [Learning roadmap](docs/LEARNING.md) · [Research and limitations](docs/RESEARCH.md) · [PRD](docs/PRD.md).

