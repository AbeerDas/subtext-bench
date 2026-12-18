# Research workflows and their sources

Reviewed 17 December 2026. These are original repository-specific instructions in the [Agent Skills format](https://agentskills.io/specification). Open the relevant file directly or let a compatible client discover the project directory. No third-party plugin, executable or persistent agent configuration is bundled.

| Local workflow | What it produces |
| --- | --- |
| [Evidence](../.agents/skills/subtext-evidence/SKILL.md) | Evidence note, near-duplicate search, source audit and exclusions |
| [Evaluation](../.agents/skills/subtext-evaluate/SKILL.md) | Scoring checks, coverage report and a list of untested paths |
| [Report](../.agents/skills/subtext-report/SKILL.md) | Table with claim boundaries, reproducible inputs, alternative explanations and remaining checks |

## Selection and currency

The review favored primary project files with detailed procedures for Inspect, evaluation validity, log analysis, and research reporting. The [Inspect Evals contributor checklist](https://github.com/UKGovernmentBEIS/inspect_evals/blob/main/EVALUATION_CHECKLIST.md) is the comparison point for public submissions. Authoring a task for a private study does not imply registration.

[Generality Labs](https://github.com/Generality-Labs/agent-skills) lists the seven Inspect workflows together in its [November 2026 changelog](https://github.com/Generality-Labs/agent-skills/blob/main/CHANGELOG.md). [Meridian Labs](https://github.com/meridianlabs-ai/inspect-skills) documents its Inspect tooling in a [changelog](https://github.com/meridianlabs-ai/inspect-skills/blob/main/CHANGELOG.md) that included 0.4.5 on September 26. The [Orchestra Research collection](https://github.com/Orchestra-Research/AI-Research-SKILLs) files below declared 1.0.0 and 1.2.0 respectively. These are versions observed during review. Upstream main-branch links can change. Before adopting upstream code, inspect a specific commit, dependencies, license and permissions. The local text in this Git revision is the reproducible workflow.

## What was adapted

| Original procedure | Maintainer | Project decision or remaining step |
| --- | --- | --- |
| [Design a task](https://github.com/Generality-Labs/agent-skills/blob/main/plugins/inspect-evals/skills/create-eval/SKILL.md) | Generality | Keep one target under test and state what the scorer can see. Separate forecasting from generation in [the Inspect guide](inspect-field-guide.md). |
| [Inspect the source](https://github.com/Generality-Labs/agent-skills/blob/main/plugins/inspect-evals/skills/investigate-dataset/SKILL.md) | Generality | Check the original release against the paper, including [four-vote cases and label coverage](replication-audit.md). |
| [Review validity](https://github.com/Generality-Labs/agent-skills/blob/main/plugins/inspect-evals/skills/eval-validity-review/SKILL.md) | Generality | Ask whether the name, cases and score justify the [proposed interpretation](measurement.md). Reject a broad EQ interpretation. |
| [Test coverage](https://github.com/Generality-Labs/agent-skills/blob/main/plugins/inspect-evals/skills/ensure-test-coverage/SKILL.md) | Generality | Check a successful answer, a format error, a missing case, a boundary value and a label-order mistake. See the root test files. |
| [Read a saved run](https://github.com/Generality-Labs/agent-skills/blob/main/plugins/inspect-evals/skills/read-eval-logs/SKILL.md) | Generality | Inspect one transcript and check the recorded input against the expected question before aggregating. Use the [local reader](circa-inspect.md). |
| [Trace errors](https://github.com/Generality-Labs/agent-skills/blob/main/plugins/inspect-evals/skills/check-trajectories-workflow/SKILL.md) | Generality | Compare invalid completions, transport failures, prompt leaks and actual interpretation errors separately. This step awaits an authorized run. |
| [Write an evaluation report](https://github.com/Generality-Labs/agent-skills/blob/main/plugins/inspect-evals/skills/eval-report-workflow/SKILL.md) | Generality | Record exact configuration, case coverage, baselines and failed examples. Use [the run record](run-record.md). |
| [Choose Inspect components](https://github.com/meridianlabs-ai/inspect-skills/blob/main/plugins/inspect-skills/skills/map-inspect-packages/SKILL.md) | Meridian | Use core Inspect plus a deterministic scorer for public votes. The first study needs no tools or simulated partner. |
| [Inspect one log](https://github.com/meridianlabs-ai/inspect-skills/blob/main/plugins/inspect-skills/skills/reading-logs/SKILL.md) | Meridian | Use saved samples to diagnose a single error. Keep raw transcripts local and write aggregate summaries. |
| [Analyze logs](https://github.com/meridianlabs-ai/inspect-skills/blob/main/plugins/inspect-skills/skills/analyzing-logs/SKILL.md) | Meridian | Check coverage and save a repeatable analysis in code. Recompute metrics offline before comparing runs. |
| [Monitor runs](https://github.com/meridianlabs-ai/inspect-skills/blob/main/plugins/inspect-skills/skills/babysitting-evals/SKILL.md) | Meridian | Use a single-sample preflight and bounded concurrency. Stop a failed setup before scaling. No background service is installed. |
| [Compare model configurations](https://github.com/Orchestra-Research/AI-Research-SKILLs/blob/main/11-evaluation/lm-evaluation-harness/SKILL.md) | Orchestra | Record model revision, zero-shot or examples, seed and decoding choices. The project uses one runner to keep the prompt path comparable. |
| [Draft a research paper](https://github.com/Orchestra-Research/AI-Research-SKILLs/blob/main/20-ml-paper-writing/ml-paper-writing/SKILL.md) | Orchestra | Verify a citation against the original, separate evidence from hypotheses and map each table claim to its inputs. |

## Review record

- **Evidence.** Re-checked the Circa release against the paper and the source README. Preserved the unexpected four-vote records. The CSC comparison uses the part with separate writer and evaluator fields. The review of nearest work changed the proposed novelty claim.
- **Evaluation.** Compared the full-data text baselines in ten held-out situations. Checked the public 100-row exercise with fixed and synthetic outputs. Reviewed the optional assignment path, including rejection of stale case IDs. See [the reporting matrix](standards.md) for untested paths.
- **Reporting.** Separated arithmetic on published tables, fresh computations on public data and invented scoring examples. Current documentation records known overlap, sample dependence and negative results. No provider transcript or participant study exists to review.
