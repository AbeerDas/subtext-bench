# What would be worth publishing?

> **Pilot update.** This page records earlier planning or source-specific checks. See the [completed results](results.md), [three-source protocol](pilot-protocol.md) and [run history](run-history.md) for current evidence.

**Can a model distinguish agreement from enthusiasm without inventing anger?** A text reader can reasonably answer yes, reluctantly and no sign of irritation all at once. The hard test is whether the model changes only the judgments that human readers change when earlier messages differ.

This is research in **pragmatics**. That means studying what people communicate beyond the literal words. In text, punctuation, the previous turn, obligations, familiarity and old conflicts can supply evidence. Missing prosody is a real information limit. “Unclear” is a useful answer. Consistent misunderstanding, reasonable disagreement and a writer being misread are different findings.

## Which parts have been done?

| Claim | Strongest challenge | Where this leaves us |
| --- | --- | --- |
| Models can miss indirect meaning | [Circa](public-evidence.md), [DRInQ and ImplicatureX](evidence-pragmatics.md) and [PILAPS](https://arxiv.org/abs/2611.25459) already study pragmatic interpretation. PILAPS is a bilingual preprint reporting more literal errors in conversational items. See its [release](https://github.com/JianiCao/PILAPS). | Treat literal errors as an existing research question. Test both missed subtext and invented subtext. |
| Keep a line fixed and change the history | [HedgeDecode](https://www.kaggle.com/competitions/kaggle-measuring-agi/writeups/hedgedecode) already tests when response policy should change or stay stable. | Use same-text comparisons as a method. The design alone establishes little novelty. |
| Keep disagreement | [Lombardi and Lenci](https://aclanthology.org/2026.lrec-1.389/) compare distributions of interpretations. [CSC](public-csc.md) preserves writer and observer scores. | Forecast the separate reader distributions. Keep writer and recipient reports apart. |
| Benchmark emotional intelligence | [Comparable benchmarks](evidence-eq.md) already cover emotional inference, passive aggression and replies. | Name the exact error. A score for a single social ability cannot rank general emotional intelligence. |
| A model recognizes hesitation but replies poorly | [Interaction research](evidence-interaction.md) motivates separating understanding and action. | Generate the reply in a fresh session. Judge whether it leaves room to decline, overreacts or applies pressure. |

**Gap worth testing.** We found strong partial precedents. We did not locate a verified public release with the same casual exchange, multiple plausible histories and wordings, independent judgments on all three axes, and separate reply assessments. This search cannot prove the absence of such a release. Recheck [the search log](evidence-pragmatics.md) and new preprints before making a priority claim.

## Why we changed the first experiment

The [original planning brief](Reading_Between_the_Lines.pdf) is archived for its examples and design history. The active decision is **public data only, no recruiting**. The brief's collection plan is deferred. Its blanket five-vote assumption for Circa is corrected by the [release audit](replication-audit.md). Follow [the CEI correction notes](evidence-eq.md) and [DRInQ version notes](evidence-pragmatics.md) before quoting results.

1. **Audit real human judgments, completed.** [Circa](public-circa.md) is useful for indirect answers but thin on the motivating expressions. [CSC](public-csc.md) supports an observer–writer comparison and explicitly identifies a relationship. Treat each source as its own task.
2. **Check shortcuts, completed for Circa.** A [simple answer-only model](public-baselines.md) won all ten situation comparisons against the same method using both fields. A strong model might succeed by exploiting wording. Compare it with the same model given less information. Include cases where context adds no value.
3. **Run a small public comparison, pending.** Use [the fixed 100-row task](circa-inspect.md) for input and scoring checks. It has ten question families. Choose two accessible model snapshots and one local open-weight model if available. Check one saved example first. Preserve invalid outputs, costs and logs. Treat every inspected case as development material.
4. **If the setup works, freeze a larger public study.** Choose a new set of question groups excluding all smoke examples and matching questions. Run each model on the same answers under answer only, question plus answer, and the complete reader context. The current Inspect task provides the complete view. Add and test the reduced prompt functions before estimating the effect. Compare individual-vote Brier loss on identical rows. Report each situation, the pooled result, group-level uncertainty, duplicate sensitivity and coverage. Select the primary comparison before reading model outputs.
5. **Decide which paper is justified.** A public-data paper could ask when simple cues rival contextual reading and how grouping or collapsed labels change evaluation conclusions. It needs matched model runs, robustness analysis and a careful comparison with the source baselines. A stronger paper about reluctant agreement needs suitable independent labels. Pause that claim unless an existing release supplies them or a separate future study is approved.

## How much work?

Planning estimates for a single researcher familiarizing themselves with Python. These are working budgets, not deadlines or power calculations. Actual runtime depends on provider, queue and reasoning settings.

| Scope | Unit and scale | Decision it supports |
| --- | --- | --- |
| Reproduce existing analysis | Two public files, usually a short local session | Do the published labels and the measured reference values reproduce? |
| Model smoke run | 2 models × 100 rows × 1 view = 200 generations plus authorized diagnostics. Reserve a day for setup and log review. | Can we collect valid predictions within cost and data-use limits? |
| Public pilot example | 3 models × 300 fresh cases × 3 views = 2,700 generations before retries or repeat prompts. Allow several days for sampling, prompt tests and review. | Do models gain from the question or from the earlier situation? This scale is illustrative. Plan precision from clustered pilot differences. |
| Paper | Several additional weeks for a comparison, checks, reproducible package, negative findings and review. | What conclusion survives deduplication, altered label rules, model versions and alternate explanations? |
| Optional new labels | 12 situations × 6 versions × 5 ratings = 360 reader rows. Three reply reviews per subtle chat per model are separate. | Can readers separate willingness, commitment and irritation in believable texting? This phase is on hold. |

Use the [run record](run-record.md) to estimate dollar cost from measured input, output and any billed reasoning tokens at the actual provider rates. No credentials are needed for the current results. Keep provider secrets local. Repeated model samples are not additional stories.

## What would make us stop or change course?

- If a cue occurs only a handful of times, report coverage and avoid claiming a ranking on that cue. The 12 “I guess” answers are an example.
- If score differences disappear after grouping by question, report sensitivity to the split. If the model has memorized public answers, test independent sources and qualify any generalization.
- If format errors dominate, debug on the development set and reserve fresh questions. Never retry only the low-scoring outputs.
- If the context rarely changes readers’ views, stability is meaningful. Where human evidence is absent, a change in model output shows sensitivity only.
- If a cheap baseline matches a frontier system, first check leaks, target wording and failure rates. A robust null result is publishable evidence in the right framing.

For later options see the [situation menu](situations.md), [relationship design](relationships.md), [deferred protocol](study-design.md), [preregistration draft](preregistration.md) and [reporting checks](standards.md).
