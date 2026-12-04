# Research record

The separate [reliability and security engineering report](RELIABILITY-REPORT.md) records the 100-case engineering matrix, matched local Mistral probe and real pilot history. Its data and conclusions are distinct from frozen ALTERBench and independent human evaluation.

The final RC1 experiments and their limits are in docs/RELEASE-RC1.md. Constrained Mistral improved structured validity in a paired rerun. No ranking variant was activated. The sufficient-intelligence probe reports verified citation quality separately from choice accuracy.

## Second local experiment batch

The ranking comparison now includes five routes on 40 public titles from the captured pilot window. The five AI-authored proxy queries were specified before running the ranking methods. BM25 scored .910 mean nDCG@5, relative to .861 for reciprocal rank fusion and .844 for local all-MiniLM embeddings. Mistral produced one valid ranking across five requests. The raw failures and prototype baseline remain available. See research/ranking/README.md for recall, project coverage and cost-of-computation limits.

The separate routing permutations probe reordered four development cases and compared deterministic, frozen adaptive, direct and fixed-branch selection on identical evidence. Results were 4/4 at zero calls, 3/4 at three calls, 3/4 at four calls, and 2/4 at ten calls respectively. The frozen adaptive route again lost a singleton partial case to invalid indices. Fixed branches failed both the quiet and singleton cases. All routes got the two-option and conflicting-evidence missions correct because verification applied the same declared rubric. This supports bypassing inference for rule-defined filtering and keeping verification independent. It cannot answer whether multiple inference workers improve ambiguous research tasks. Use `python research/alterbench/routing_probe.py --out /tmp/alter-routing-new.json` to reproduce. The sealed split was untouched.

## AI-assisted label and delegation audit · 2 December 2026

The audit independently implemented rules for source coverage, changed evidence, mission conflicts and decision ties. It agreed with the frozen states and evidence IDs on 24/24 development and validation scenarios. Three diagnostic direct-model calls with local mistral:latest also agreed on the selected cases. The two partial-coverage labels count verified findings despite one unavailable source. Mission ties and uncertain cells require human decisions. The labels are determinate under the stated synthetic rubric, while real materiality and partial usefulness remain judgment calls.

A deterministic ALTER run agreed on 24/24 and needed no model calls. Median fixture processing was about 0.086 ms on this run. It uses the same rule-defined evidence and rubric as the dataset, so this is a consistency check. It excludes scheduler, network, database and model work. It cannot establish superiority on real relevance judgments. The historical adaptive, direct and fixed worker results remain intact, including adaptive's validation loss and the invalid singleton ranks. Their main lesson is to spend inference on genuine uncertainty. Ranking zero or one known item adds overhead and creates a failure path. Multiple workers are justified only when there is independent evidence to gather or explore and a measurable quality or latency gain under matched resources.

Run `python research/alterbench/audit.py --local-probe --out /tmp/alter-audit-new.json` from the WSL project environment. The audit reads the original dataset digest and scores only development and validation. Results are in research/experiments/label-audit-001. Human labels, time savings and held-out evaluation are pending. The exploratory ranking protocol and two-query smoke results are in research/ranking/README.md.

## Validation failure diagnosis · 30 November

The frozen A policy failed radar-08 and steward-08, both partial-coverage cases with exactly one eligible finding. The archived failures recorded ValueError after a single model call. A targeted replay with matching prompt hashes recorded invalid_selection for both. A further instrumented local replay supplied index [1]. The Radar model returned [1,2,3,4]; the Steward model returned [1,0,2,3]. The selection guard correctly rejected indices outside the supplied set. The resulting UNKNOWN discarded the one recoverable finding the rubric expected under PARTIAL. B1 matched both expected results. See research/experiments/validation-diagnostic/. The original output sequences were not retained; the arrays are diagnostic replay evidence. Neither policy nor scores were changed in the frozen comparison. The application can order a singleton deterministically. This explains these cases; it does not establish a general quality or labor advantage. Held-out predictions remain unobserved.

**Question.** In bounded recurring technical work, does adaptive delegation preserve verified outcomes while reducing human active effort and model usage? The zero-spend deployment adds a comparison of calls and tokens on a local small model and, when eligible, a free Gemini model. Human time, correctness and authorization are separate outcomes.

| Anchor | Relevance | Limit of the inference |
|---|---|---|
| [Intelligent AI Delegation](https://arxiv.org/abs/2602.11865) | Provides vocabulary for deciding what to delegate and how to retain oversight. | Conceptual prior. It supplies no measurements of ALTER. |
| [Building effective agents](https://www.anthropic.com/research/building-effective-agents) | Motivates comparing simple workflows, single workers and bounded parallel branches. | Vendor engineering experience does not establish which route wins on our tasks. |
| [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) | Makes the actual outcome, full trace and independent grading central to evaluation. | Our synthetic labels still need human review. |

## Local selection pilot

The predeclared protocol and frozen scenario manifest are in `research/alterbench/`. Data are synthetic and AI-authored. No public redistribution of private repository text or credentials is needed. Three policies were run on matched authorized snapshots and the same local model. All used the same independent verifier. The measured unit is evidence selection and ranking inside the template, conditional on an already compiled contract.

| Development variant | Correct terminal outcome and findings | Model calls | Input tokens | Output tokens |
|---|---:|---:|---:|---:|
| Adaptive selection (A) | 13 / 18 | 10 | 2,040 | 469 |
| Direct single worker (B1) | 9 / 18 | 18 | 3,279 | 579 |
| Fixed branches plus synthesis (B2) | 5 / 18 | 46 | 6,087 | 1,653 |

Raw outcomes, exact model digest, dataset and implementation hashes, configuration and failure records are in `research/experiments/paired-dev-001/`. Five adaptive cases failed selection validation. For example, on radar-01 the direct variant passed while the adaptive variant failed. A quiet or baseline run often avoided a model call. The input signals and prompt formatting of this research harness differ from the interactive product. Outcomes apply to this harness and model. One stochastic trial per variant per case, related synthetic cases and small sample size preclude a general superiority claim.

## Field observations and open evidence

The separate validation split contained six cases. Adaptive selection matched four, using six calls and 1,393 input plus 270 output tokens. The direct baseline matched all six with six calls and 1,513 input plus 195 output tokens. Fixed branching matched five, using 17 calls and 3,120 input plus 558 output tokens. Adaptive lost on outcome quality against the direct route on this split. Combining the splits would obscure this reversal. Raw rows are in `research/experiments/paired-validation-001/`.

The two live trials are integration demonstrations. The first preserved a partial repository result when the model altered a title. The revised adapter returns positions in an input set and the renderer uses retrieved text. Successful local inference in these trials is separate from the mocked Gemini transport tests.

No manual baseline, signed net human minutes, user satisfaction, external provider expenditure savings or population confidence interval was measured. The free-tier cloud comparison requires account-level proof, quota and approved public inputs. Keep cost per recovered hour unavailable until measured positive human minutes exist. The frozen held-out split has not been used for tuning. Performance reports should show the case counts, abstentions and negative results alongside resource use.

