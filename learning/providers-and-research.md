# Model routing under a hard resource constraint

Follow `worker.execute`, `provider.HostedModel.generate` and `quota.Quota.reserve`. Separate three decisions on paper: which source may be read, which data may reach the model, and how much quota the call may consume. Every run belongs to one approved contract version. A model can propose output but cannot grant authority.

**Exercise.** Interleave two workers trying to consume the last available call. Explain the result with and without BEGIN IMMEDIATE. Kill a process after it reserves quota. Identify which counter still includes the abandoned attempt. Repeat with a quiet run and predict whether inference is called.

**Research walkthrough.** Inspect the case manifest and the report from one local model trial. Identify the primary outcome, comparison baseline, source provenance, and missing measurements. Tokens are resource use. Human attention requires direct timing. Neither elapsed model latency nor one successful run establishes labor savings.

**Interview question.** How would you separate the benefit of routing from the benefit of a stronger model? Keep model, source snapshots, permissions, limits, rubric and task order controls matched. Compare execution policies, stratify by task family, report paired raw outcomes and include failures. Compare model sizes in a separate experiment.

[Gemini structured outputs](https://ai.google.dev/gemini-api/docs/structured-output) · [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs) · [Whole-run evaluation](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)

