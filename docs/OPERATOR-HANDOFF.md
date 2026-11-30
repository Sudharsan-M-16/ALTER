# ALTER v0.1 · Operator and research handoff

30 November 2026 · Checkout `C:\Users\sudha\ALTER` · FedoraLinux-42 under WSL

**Resume here.** Read the next real digest, record which items earned your attention and why, and begin independent label review. The daily responsibility is active. Its ID is `78501c3ba53845f6857b603dee9c7ce5`. Its 30-day read-only source grant expires on 30 December 2026 at 16:13 IST. The per-run, daily and monthly monetary caps are $0. Paid fallback is disabled.

## 1. Start, check and stop

From Windows PowerShell, enter Fedora:

~~~powershell
wsl -d FedoraLinux-42
~~~

Use the following in Fedora at the start of each session. Subsequent command blocks use this shell and checkout.

~~~bash
cd /mnt/c/Users/sudha/ALTER
source ~/.local/share/alter-dev/venv/bin/activate
curl -fsS http://127.0.0.1:8765/api/v1/health
~~~

If health reports `"scheduler":"running"`, use the existing server. Open **http://127.0.0.1:8765** in Windows. If the service is stopped, start it in the foreground:

~~~bash
python -m alter web --provider-config config/local-model.json --port 8765
~~~

Press **Ctrl+C** in that terminal for a graceful stop. For the existing background launch, run the following in Fedora. It identifies the current loopback listener and signals only the matching ALTER command in this checkout.

~~~bash
python - <<'PY'
import os, re, signal, subprocess
from pathlib import Path
listeners = subprocess.check_output(["ss", "-Hltnp", "sport = :8765"], text=True)
for line in listeners.splitlines():
    match = re.search(r"pid=(\d+)", line)
    if "127.0.0.1:8765" not in line or not match:
        continue
    pid = int(match[1])
    proc = Path("/proc") / str(pid)
    args = (proc / "cmdline").read_bytes().split(b"\0")
    expected = [b"-m", b"alter", b"web", b"--provider-config", b"config/local-model.json", b"--port", b"8765"]
    if args[1:1+len(expected)] == expected and (proc/"cwd").resolve() == Path.cwd().resolve():
        os.kill(pid, signal.SIGTERM)
        print("Requested graceful ALTER shutdown")
        break
else:
    print("No matching ALTER listener found")
PY
~~~

Stopping the server preserves the active contract, reports and schedule under `~/.local/share/alter/state`. Closing the browser leaves the server running. The scheduler can run only while Fedora and the backend are awake; on restart it catches up to the latest due slot.

## 2. Open the worksheet and complete independent review

~~~bash
less research/alterbench/WORKSHEET.md
~~~

Press `q` to exit. For a Windows editor, run `notepad.exe "$(wslpath -w "$PWD/research/alterbench/WORKSHEET.md")"`. Keep personal answers in a private copy:

~~~bash
mkdir -p ~/.local/share/alter/research
cp -n research/alterbench/WORKSHEET.md ~/.local/share/alter/research/my-worksheet.md
read -rp 'Reviewer initials or pseudonym: ' reviewer
python research/alterbench/review.py --reviewer "$reviewer" --out ~/.local/share/alter/research/label-review.json
~~~

For each input, write your expected terminal state, required evidence IDs and rationale before revealing the proposed label. Record real disagreements. The same reviewer and output path resume an interrupted review. Keep the original worksheet, dataset, manifest and previous experiment directories intact. If a label needs correction, stop before final scoring and document the discrepancy for a versioned evaluation.

## 3. Measure genuine human supervision

Open `less research/alterbench/TIMING.md` for the recording table. Use six matched pairs across the three workflows, with three manual-first and three assisted-first. Use development cases or fresh authorized public snapshots. Predeclare the task, source access, output and grading criteria for each pair.

Time the manual deliverable and its verification with a stopwatch. In the assisted arm, separately time setup, instructions, approval, review, correction, repair and administration. Pause during unattended inference and unrelated interruptions. Enter observed zeroes explicitly and leave missing observations blank. In **Run detail → Record active time**, select the category, enter measured seconds, and save. Use `manual_baseline` for the matched manual observation. Keep snapshot IDs, order, quality, failures, missed escalations and interruption counts in the private worksheet.

For a fully observed pair, signed minutes recovered = (manual active seconds − total assisted active seconds) / 60. Report quality alongside time and retain negative differences. No genuine matched human timings have been reported.

## 4. Score the held-out split once, after human review

Use the same local model and frozen protocol recorded in `research/experiments/paired-validation-001/manifest.json`. Check the installed model digest against that manifest before scoring. The first command shows local model metadata without generating a response.

~~~bash
curl -fsS http://127.0.0.1:11434/api/tags | python -m json.tool
cat research/experiments/paired-validation-001/manifest.json
sha256sum research/alterbench/scenarios.jsonl
~~~

Expected dataset SHA-256: `8898ea97f42bb87baab03b87fab16daf4803dcb78784557131065f4b40a78d7e`. When the model and dataset match, all 30 labels have independent approval and the final output directory is new:

~~~bash
python research/alterbench/run.py --split heldout --label-review ~/.local/share/alter/research/label-review.json --out research/experiments/final-heldout-001
python research/alterbench/summarize.py research/experiments/final-heldout-001
~~~

Expect six cases × three variants = 18 rows. Preserve every outcome. If interrupted, retain the partial directory and document the interruption before deciding how to complete the study. Keep held-out feedback out of tuning.

## 5. Find results and learning materials

All paths below are relative to `C:\Users\sudha\ALTER`.

| Material | Location |
|---|---|
| Original product vision and release requirements | `docs/PRD.md`, especially §§0A, 0B, 18A, 24A and 24B |
| Architecture, decisions, verification and session history | `docs/ARCHITECTURE.md`, `docs/adr/`, `docs/VERIFICATION.md`, `docs/PROGRESS.md` |
| Protocol, dataset manifest and research interpretation | `research/alterbench/PROTOCOL.md`, `research/alterbench/manifest.json`, `docs/RESEARCH.md` |
| Raw paired runs and validation failure diagnostics | `research/experiments/paired-dev-001/`, `paired-validation-001/` and `validation-diagnostic/` under the same parent |
| First pilot contract, report and digest | `research/experiments/personal-pilot-001/` |
| Live demonstrations | `research/experiments/live-001/`, `live-002/`, `steward-repeat-001/`, `local-compiler/`, `format-mission/` |
| Learning and portfolio defense | `docs/LEARNING.md`, `learning/research-engineering.md`, `learning/providers-and-research.md`, `learning/contracts-and-evidence.md`, `learning/recovery.md`, `learning/product.md`, `docs/DEMO.md` |

## 6. Export a complete digest

In **Run detail**, open the desired completed pilot run and select **Download deliverable**. The JSON download contains both the structured report and its rendered Markdown. **Settings & usage → Export local workspace** has broader scope and includes other responsibilities.

To export separate files, list pilot runs, copy the desired run ID, then use:

~~~bash
curl -fsS http://127.0.0.1:8765/api/v1/runs | python -c 'import json,sys; [print(r["id"],r["state"],r["slot"]) for r in json.load(sys.stdin) if r["contract_id"]=="78501c3ba53845f6857b603dee9c7ce5"]'
read -rp 'Pilot run ID: ' run_id
python - "$run_id" <<'PY'
import json, re, sys
from pathlib import Path
from urllib.request import urlopen
run = sys.argv[1]
if not re.fullmatch(r"[0-9a-f]{32}", run):
    raise SystemExit("Invalid run ID")
base = "http://127.0.0.1:8765/api/v1/runs/" + run
with urlopen(base, timeout=10) as response:
    if json.load(response)["contract_id"] != "78501c3ba53845f6857b603dee9c7ce5":
        raise SystemExit("Choose a run of the research pilot")
with urlopen(base + "/artifacts", timeout=10) as response:
    data = json.load(response)
if data["json"] is None or data["markdown"] is None:
    raise SystemExit("This run has no published digest")
dest = Path.home()/".local/share/alter/research/exports"/run
dest.mkdir(parents=True, exist_ok=False)
(dest/"report.json").write_text(json.dumps(data["json"], indent=2), encoding="utf-8")
(dest/"digest.md").write_text(data["markdown"], encoding="utf-8")
print(dest)
PY
~~~

The first baseline run ID is `fca4ae8e67d9418e9f3ec882a31a4b1a`. Run exports include reading notes, provenance, coverage and limitations. A quiet run may contain zero findings.

## 7. Remaining gates and limitations

The latest pilot release passed 80 tests, a clean installation and the Chromium user journey. One upstream test-client deprecation remains. Development scores were 13/18 adaptive versus 9/18 direct; validation scores were 4/6 versus 6/6. Diagnostic replays showed the model inventing extra ranking indices for singleton inputs. Retain the failures and the original scores.

Independent label adjudication, the subsequent held-out evaluation, measured manual/assisted effort, the user's unaided technical demonstration, and account-specific Gemini verification remain open. Cloud comparison requires a verified unbilled account and approved public inputs. Current pilot coverage spans the latest 40 entries in five arXiv categories. The digest selects up to five findings using term overlap; abstract-based reading notes do not establish peer-review status or validate experimental claims.

## Future study · Personalized research relevance ranking

**First collect feedback from real digests.** In a private log, record run ID, paper ID, display rank, project, and an explicit rating such as skip, relevant, or worth reading now. Add a short reason and, when known, whether the paper led to reading, an experiment or a project decision. Unrated items stay unlabeled. To reduce top-five exposure bias, occasionally ask for ratings on a blinded sample of lower-ranked candidates from the same saved snapshot. Keep participation voluntary.

After enough judged days exist for a time-separated comparison, predeclare a new protocol and dataset outside ALTERBench. Compare (1) the current weighted keywords, (2) BM25 over titles and abstracts, (3) cosine similarity using a local embedding model, (4) bounded local Ollama reranking, and (5) hybrid lexical and embedding retrieval with reciprocal-rank fusion. Keep candidate snapshots, project descriptions, eligibility rules and five-result output cap matched. Freeze model digests and settings, group paper versions together and reserve later days for evaluation. Do not feed future ratings back into earlier rankings.

Evaluate paired nDCG@5 on sufficiently judged candidate pools, usefulness at five, project coverage, human review time, latency, calls and tokens. Report judgment coverage and uncertainty by day. All inference and storage must stay local within zero additional spend. Insufficient feedback means report insufficient evidence. This is a proposed experiment only. The next session should collect feedback and review readiness before writing ranking code.
