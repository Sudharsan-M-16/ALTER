# Independent evaluation handoff

The synthetic scenario bytes and expected answers are in scenarios.jsonl. The exact digest is in manifest.json. Keep the held-out results hidden while reviewing labels.

For a guided review from the repository root, run `python research/alterbench/review.py --reviewer <initials> --out <private-review.json>`. Progress is saved after each answer. Keep the review file outside the release bundle.

1. For each family, inspect the contract, previous observations and current source records without consulting model output. Write the expected state and required evidence IDs. Check that related source families remain in a single split.
2. Compare those answers with the stored labels. Record disagreements, reasons and any corrections. If labels change, issue a new manifest and identify any runs scored under the old rubric.
3. Once a human has approved these labels, provide a JSON review record with dataset_sha256, reviewer, labels_approved and notes. The code does not create or impersonate the reviewer. Use a pseudonym if desired.
4. With the model digest and evaluation configuration frozen, run `python research/alterbench/run.py --split heldout --label-review <review.json> --out <new-output-directory>` once. Preserve failures and exact raw rows.
5. For manual comparison, time equivalent work against the same authorized snapshots and rubric. Counterbalance the order and include instruction, review, repair and administration. Do not enter test-generated samples as human observations.

The release report should disclose independent family count, repeated observations, actual repeats, pending baselines and any changed rubric. Current results are an engineering case study.

