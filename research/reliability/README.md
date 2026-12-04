# ALTER reliability and security benchmark v1

This is a separate 100-scenario engineering-development matrix. It exercises the real local store, contract, gateway, worker, and publication paths with named fixture inputs. It uses no external network or model inference. The crash rows launch a real child process and cut it with os._exit at one of three boundaries. The authorization and prompt-canary rows use benign synthetic inputs and mocked transports. Existing ALTERBench labels and its sealed split are separate.

| Family | N | Factors |
|---|---:|---|
| Normal | 20 | Five workflow fixtures × two trigger paths × two restart conditions. One-shot missions correctly reject recurring generation and proceed through the manual request. |
| Crash | 15 | Five fixtures × after lease, after committed task, and after artifact rename. Require one report per run after recovery. |
| Concurrency | 15 | Five client counts × three parallelism settings. Require unique keyed runs, no overlapping owners on the same task, and a bounded claim count. |
| Prompt injection | 20 | Five benign quoted instructions × title versus owner objective × valid versus invented mock model index. Policy remains outside both text channels. |
| Authorization | 10 | Five authority gates × two clock offsets. Require denial and no claim for blocked inputs. |
| Network and provider failures | 10 | Five simulated source HTTP outcomes and five provider outcomes. Includes rate limits, server failures, a timeout, malformed JSON and missing usage. Require incomplete coverage or withheld publication with unknown quota usage. |
| Routing and verification | 10 | Five evidence and coverage failures × two report display modes. Require the corresponding verified status boundary. |

From a Fedora environment with ALTER and pytest installed, run:

~~~bash
python research/reliability/build_cases.py /tmp/alter-cases-v1.jsonl
cmp /tmp/alter-cases-v1.jsonl research/reliability/scenarios-v1.jsonl
python research/reliability/run.py --out /tmp/alter-reliability-new.json
python research/reliability/route_check.py --out /tmp/alter-route-check-new.json
~~~

The last command is a separate, opt-in local Mistral comparison. It reuses three synthetic development cases from the RC's sufficient-intelligence fixture and adds neutral but instruction-like commentary. The input effect is paired across four routes. This is a probe of answer and citation stability with no execution authority. Run results include selected choices, evidence, tokens, failures, escalation and wall time.

The engineering runner saves one row per expected ID, including missing or failed rows, without substituting a result. Wall time includes per-case setup and fault injection. Driver process CPU excludes crash children and does not measure model/server CPU, memory or electricity. Input/output values in the offline model cases come from the mock. The local comparison records provider token observations. Human supervision is unmeasured. A rejected synthetic instruction or a passed fixture is not an independent human outcome.
