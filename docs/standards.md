# Reporting and release checks

> **Pilot update.** This page records earlier planning or source-specific checks. See the [completed results](results.md), [three-source protocol](pilot-protocol.md) and [run history](run-history.md) for current evidence.

Review date · 17 December 2026. This is a working self-assessment. It does not represent certification by any standards body, venue or benchmark registry. The current version is a private research repository.

## What was checked

| Reference and scope | Evidence in this revision | Still open |
| --- | --- | --- |
| [NIST AI 800-2](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.800-2.ipd.pdf), [listed as initial public draft](https://www.nist.gov/caissi/guidelines) | Separate purpose, population, data inspection, metric, baseline and limits. The [audit](replication-audit.md) checks grouping, duplication and coverage. | Revalidate the draft status, external validity, training overlap and sensitivity of actual LLM results before release. |
| [ACL Rolling Review responsible NLP checklist](https://aclrollingreview.org/responsibleNLPresearch/) | [Source register](corpus-sources.md), [public data card](data-card.md), usage boundaries, intended audience, no newly recruited participants. | Supply a complete paper checklist, compute and provider details, stakeholder impacts, authorship and asset licenses. Check the intended venue's current requirements. |
| [Inspect Evals contributor checklist](https://github.com/UKGovernmentBEIS/inspect_evals/blob/main/EVALUATION_CHECKLIST.md) | [Local validity review](#validity-review), negative tests, mock test code and a public-data scorer. [Runbook](circa-inspect.md) provides a one-sample path. | Run pinned Inspect, test provider behavior, inspect trajectories, document reproducible model baselines and produce the checklist's required submission artifacts before proposing an upstream contribution. |
| [Inspect Evals register](https://github.com/UKGovernmentBEIS/inspect_evals/blob/main/register/README.md) | Scripts work directly from a checkout. | No registration requested. For registration, check discoverability, package metadata, durable public access and a commit-pinned task link. |
| [Dataset cards](https://huggingface.co/docs/hub/datasets-cards) and [datasheets](https://arxiv.org/abs/1803.09010) | [Data card](data-card.md) separates the two downloaded inputs, observed labels, risks, intended uses and known exclusions. | No distribution of adapted rows. For a new release resolve rights, version the data, name a maintainer, document changes and publish contact and removal routes. |
| [NeurIPS 2026 Evaluations and Datasets call](https://neurips.cc/Conferences/2026/CallForEvaluationsDatasets), a past call | Its scope includes auditing evaluation design and negative findings. The proposed empirical paper could fit a similar call. | The 2026 process is not a submission target. Recheck next year's rules. A private personal URL alone does not give reviewers anonymous access. |
| [Croissant responsible AI specification](https://docs.mlcommons.org/croissant/docs/croissant-rai-spec.html) | Inputs, collection, population, provenance, known biases and limits described in prose. | For dataset submissions under the 2026 call, check both core and responsible AI metadata, hosting and access for all assets. No Croissant file or dataset release is claimed here. |

Under the cited 2026 call, executable artifacts that constitute the central contribution require accessible code at submission. An empirical or methodological paper with no new artifact has a different requirement. The default was double-blind with a stated exception. Resolve anonymity and hosting before submission. None of this changes the current private visibility.

## Validity review

| Proposed interpretation | Evidence for it | Main competing explanation | Decision |
| --- | --- | --- | --- |
| Predict public Circa votes | Original votes, gold labels checked, held-out settings and error penalties documented | A word cue, data exposure or repeated question predicts the answer | Supported as a narrow descriptive comparison. Keep the [word model](public-baselines.md) and reduced inputs. |
| Identify whose sarcasm judgments diverge | Separate writer and observer scores on a common scale | Context allocation, writer style and observer panel differ | Report the [role split](public-csc.md) descriptively. Keep the full scale and show sensitivity to the threshold. |
| Forecast reader willingness | A design, invented fixtures and tests exist | Polarity, factual feasibility and compliance could all masquerade as willingness | No human target data for the proposed construct. Defer claims. |
| Predict real-world outcomes from helpful replies | A separate [rubric](reply-review.md) is defined | Polite writing, length and judge preferences can dominate ratings | No behavioral outcome observed. Keep reply results separate and withhold claims about relationship outcomes. |

## Checks before making claims

1. Declare the primary endpoint, scope, exclusions, independent unit, version and comparison before inspecting held-out generations. Preserve an immutable copy of that decision with a timestamp. An editable [draft](preregistration.md) is not a registration.
2. Verify every cited count against the original, including [the CEI changelog](https://github.com/jon-chun/cei-tom-dataset-base/blob/main/CHANGELOG.md). Record contradictory tables and updates. Separate reported numbers, arithmetic on those numbers and fresh execution.
3. Check the [Brier convention](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.brier_score_loss.html) by hand. This project sums squared errors over classes without dividing by two. Report valid coverage and handling of missing outcomes. Avoid cross-task score comparisons.
4. Re-run matched inputs with a [formatting variation](https://arxiv.org/abs/2310.11324) and unchanged-prompt repeats. Keep failed runs. If adding a model judge, compare against independent judgments on held-out cases. [Instruction-following evaluation](https://arxiv.org/abs/2310.07641) gives a useful warning about graders.
5. Archive versioned code, environment, settings, exact sample rules, processing steps, output checksums and authorized aggregates. Confirm that prompts, hidden labels, paths, credentials and identities do not appear in public logs or version history.

**AI assistance.** AI agents drafted code, synthesized research, produced illustrative fixtures and assisted with review. The two public measurements use existing human responses and votes. No generated example supplies an empirical answer key. Human authors must verify all claims and disclosures before a paper is submitted.
