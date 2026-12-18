# Public pilot protocol

Recorded before running models on the hosted comparison set, after examining development behavior and aggregate label counts. The study is exploratory. There is no external preregistration. Local letter diagnostics began during protocol development. See [scope](scope.md), [task manifest](../study.toml) and [the implementation](../study_cases.py).

## Design

- **Development.** Reproduce the original [100-row task](circa-inspect.md). Two identical inputs recur. For version 2, generate once per distinct prompt and reuse that forecast for all corresponding vote panels. Count 98 distinct inputs and 100 scored rows. These development results guide format choices only.
- **Primary comparison.** On 100 pairs, compare full-view and answer-only losses for each system. A negative full-minus-answer difference indicates improvement. An intermediate question-plus-answer view separates the question from the situation. All three views are scored against the same original full-information votes. No shortened-view reader ratings exist.
- **Selection.** In the pinned Circa TSV, 1,377 exact setting and reply groups have at least two different literal questions. Build connected components by linking each tokenized question and its nonempty canonical form, across settings. Exclude all development components and tokenized development answers. Within setting, order candidate pairs of rows by SHA-256 of the compact JSON array containing setting, exact answer and two lexically sorted source IDs. In sorted setting order take the first eligible pair each round for ten rounds. Never reuse a normalized answer or a question component. The [selector](../circa_pairs.py) ignores votes. The digest in the manifest covers LF-terminated ordered IDs.
- **Limits.** Only 10 pairs have differing strict majorities, including three yes/no reversals. In 81 the majority is unchanged and nine lack a majority on at least one side. In 46 the entire vote vector is identical. Each pair compares two actual questions rather than a long dialogue. Repeated replies skew short. No person-level independence is assumed.
- **Secondary assessments.** Score [CEI](scope.md) votes on all 300 cases, with equal weighting of the 60 scenarios in each subtype. For [CSC](public-csc.md) select one response per writer per role using the smallest SHA-256 of compact JSON [writer ID, context ID]. There are 128 writers and 45 situation texts in the selected 256 replies. Use both outcomes of the binary split in the loss. Keep ties. Separate overcalling on 0–1 positive votes from misses on 3–4. Role, scenario and wording are confounded.
- **Hidden information.** Withhold row keys, rating counts, aggregate labels, annotation comments, experimental conditions, canonical questions, dataset names, other variants and model identities. One fresh message per prompt, no few-shot examples, tools, memory or judge. Save only protected local records. No recruitment or private chats.

## Scoring and checks

Use [version 2 prompts](../forecast_task.py) for every hosted system. A four-provider one-row development check found Markdown wrapping on two original forecasts. Keep those failures separate and apply the same stronger formatting instruction to everyone. A valid forecast is a single JSON array of nonnegative integers in label order totaling 100. No repair, reasking malformed cases or choosing a best attempt.

Divide percentages by 100. For each reader, sum squared differences from a one-hot label. Average over actual readers on each row, then equally across rows. The range is 0–2, lower is better. Give malformed responses 2 in the all-row analysis and report coverage and valid-only losses. A failed network call has no score. Withhold incomplete comparisons. Use common valid rows for paired sensitivity. Compare systems only within the same task, prompt version and output method.

Resample intact pairs with replacement within each setting for paired differences. Use 10,000 draws, seed 42, and the central 95% interval. Keep both questions, the observed panels and all paired forecasts together. Treat intervals as descriptive sensitivity conditional on the public sample. Selection is deterministic. This ignores new readers, repeat runs and possible training exposure. A positive change after swapping the two full forecasts within each pair suggests that forecasts aligned with the right questions. An invariant forecast has zero swap gain. Also compare assigning the pair's average forecast to both rows to penalize needless changes. Interpret subgroup results descriptively.

The [MLX diagnostic](../local_probe.py) uses different elicitation. Normalize next-token scores over single letters, repeat in reverse option order, restore class labels and average. Report order sensitivity and how much original probability the choices received. This cannot rescue strict-format failures. Keep these scores separate from direct percentage forecasts.

## Reproducibility

Run from the repository root with Python 3.12. Use the [data card](data-card.md) for the original downloads. The [CEI release](https://github.com/jon-chun/cei-tom-dataset-base/tree/ef39daebccc0012cef7fc6970c96fbaac7808050/data/human-gold) requires all five CSVs in one folder. Check the pinned byte hashes in the input builder before evaluating. Keep data outside Git.

```sh
python3.12 -B -m unittest
python3.12 check_project.py
python3.12 circa_task.py "$HOME/Downloads/circa-data.tsv" --split pairs --ids | shasum -a 256
```

The last command should yield `5aa02d8ed0540240b7ce882f8040de07d09c91c2a811267c3ed777b49ce318c3`. The original Inspect task still uses version 1 prompt text by default. Its reduced views are available via `-T split=pairs -T view=answer`. Keep Inspect and direct-run prompt versions separate.

## Exploratory contrast challenge

Added after discovering the scarcity of reversals in the unfiltered design and before running the challenge. The [selector](../contrast.py) excludes development and primary question components and normalized replies. For each five-vote row sort the zero-based vote positions by the digest of the tuple (contrast-v1, stripped ID, position). Require the first two votes to agree on Yes or No. Within the same setting and exact reply, form candidates with opposite screening decisions and distinct question components. In digest order of the version and lexically sorted IDs, reserve each available candidate without reusing a normalized reply or question component. Match each to a same-setting, same-decision control using the closest reply token count and digest for ties. The digest uses the same compact UTF-8 JSON representation as the main study.

Evaluate all 50 candidate shifts and 50 controls against the **other three votes** per row, including cases where those votes disagree with screening. Use the same full version 2 prompt. Compare matched, swapped and pooled forecasts by screening group. As a descriptive check, count when both model choices follow a confirmed yes/no reversal. A tie for the top choice does not count as success. No view-removal results are inferred for this challenge. The sample is deliberately enriched and cannot estimate prevalence. It reuses the release and possibly readers. It supplies no new test of reluctance or true feelings.
