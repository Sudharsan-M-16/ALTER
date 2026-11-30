# Manual versus assisted supervision study

Measured human times are currently missing. Use 6 matched tasks, two per workflow, drawn from development scenarios or fresh public snapshots. Keep the held-out labels sealed. Pair tasks of comparable scope and difficulty; use different records within each pair to reduce recall. Preassign the manual-first order to three pairs and the assisted-first order to three pairs. Use the same source access, completion criteria and evidence checks in both arms.

1. Before either task, write the goal, allowed sources, required output and independent quality rubric. Save the source snapshot IDs. Start a stopwatch only during active human work. Pause it during unrelated interruptions or unattended model time.
2. In the manual arm, produce and check the deliverable yourself. Record total active seconds. In the assisted arm measure setup, instructions, approval, review, correction, failure repair and administration separately. Explicitly enter observed zeroes. Leave missing values blank.
3. In ALTER open the corresponding run → Record active time. Enter the manual baseline and each assisted category in seconds. Keep the original stopwatch notes. Record unsupported claims, missed critical escalations, necessary and unnecessary interruptions, and whether the deliverable passed the same rubric.
4. Per pair, calculate (manual seconds minus total assisted seconds) / 60. Include negative values and failures. Report paired raw times and quality together; flag unmatched tasks and incomplete observations. Shared setup needs a documented allocation across runs. Do not count generated fixtures, UI tests, model latency or time between messages as participant effort.

| Pair and snapshot | Order | Manual seconds | Setup | Instruction | Approval | Review | Correction | Repair | Admin | Quality each arm | Interruptions / missed escalations |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| | | | | | | | | | | | |

Run the independent label review from Fedora WSL:

~~~bash
cd /mnt/c/Users/sudha/ALTER
source ~/.local/share/alter-dev/venv/bin/activate
mkdir -p ~/.local/share/alter/research
python research/alterbench/review.py --reviewer YOUR_INITIALS --out ~/.local/share/alter/research/label-review.json
~~~

Use WORKSHEET.md to write your own expected answers first. The guided review resumes from the saved file. If you disagree with a label, record why and version the dataset before final scoring. Once all labels are approved:

~~~bash
python research/alterbench/run.py --split heldout --label-review ~/.local/share/alter/research/label-review.json --out research/experiments/final-heldout-001
python research/alterbench/summarize.py research/experiments/final-heldout-001
~~~
