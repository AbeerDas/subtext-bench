# Compare reader forecasts on 100 public Circa examples

**What would X take Y’s answer to mean?** A model sees one situation, one question and one indirect answer. It predicts how readers would divide their votes among Circa’s eight interpretations. This tests a specific kind of implied meaning. Circa does not measure how irritated Y felt, how willing they were, or what a tactful next reply would be.

This exercise requires no recruitment. Use the [official Circa release](https://github.com/google-research-datasets/circa) from [Louis, Roth and Radlinski, EMNLP 2020](https://aclanthology.org/2020.emnlp-main.601/). Follow the [public data guide](public-circa.md) to obtain the original TSV and review reuse terms. Keep it outside this repo. The sample and scoring protocol here are a new teaching exercise, separate from the paper’s evaluation.

## Try the offline check

```bash
TSV="$HOME/Downloads/circa-data.tsv"
python3 -m unittest -v test_circa_task
python3 circa_task.py "$TSV"
```

The standard-library command prints counts and two fixed predictions. On the file checked December 17, 2026, there were **100 rows, 98 distinct visible exchanges, 500 votes and 50 unanimous rows**. Replies can recur verbatim within a question. We retain separately annotated rows. Predicting yes with certainty every time gave **1.0640** Brier loss. Predicting no every time gave **1.4560**. These are measured baselines with no model calls. Compare only results from the same sample and scoring convention. The [full-corpus text baselines](../circa_baseline.py) use a different set of examples.

### How the sample is fixed

1. Group by the exact pair `(context, question-X)`. Retain candidate groups with ten rows. The checked file contained 3,431 groups, of which 3,392 had ten rows. This eligibility rule excludes shorter groups.
2. In each of ten situations, choose the group with the smallest SHA-256 digest of the UTF-8, compact JSON array `[context, question-X]` with Unicode unescaped. Selection ignores answer content, individual votes and aggregate labels.
3. Keep all ten rows per chosen question. Sort situations and the string IDs within each group lexically. The source ID prefixed by `circa-` identifies a row. Reordering the TSV preserves selection.
4. Show the model the fixed instruction with the eight possible categories and the original context, question and answer. Withhold the canonical question, actual votes, aggregate labels, IDs and other answers. Inspect stores vote counts as local targets, separate from the input prompt.

Only **ten questions** are sampled. This is a check that the run works, with little power to rank models. The release is public and may have appeared in training data. If you tune on these examples, keep their whole families out of any later test.

| Reproduction check | SHA-256 |
| --- | --- |
| Original TSV bytes | `98454df6b716dd7ff5f83a3db298849f05414688e81c2ee21b8e5a548ed897aa` |
| Output of `python3 circa_task.py "$TSV" --ids` with LF endings | `c327588a6bf53ee8cb344df15e64261757e8dfa1c6dfb57d7187542cdc6b6b3e` |

## Optional Inspect run

Use the Python environment and [provider setup](inspect-field-guide.md) described in the field guide. The [task](../circa_task.py) is version 1.1.0. Set `MODEL` to one accessible provider/model identifier. The commands below send the public exchanges to that provider and may incur charges. Check the applicable terms and price first. No original exchanges appear in this repository.

```bash
TSV="$HOME/Downloads/circa-data.tsv"
: "${MODEL:?Set MODEL to an accessible provider/model ID}"
inspect eval circa_task.py@circa_votes -T tsv="$TSV" --model "$MODEL" \
  --max-connections 1 --max-retries 1 --no-log-model-api --log-dir logs/circa-a
inspect view --log-dir logs/circa-a --no-trust-content
```

Expect 100 sample generations per model before retries, with no judge-model calls. For a cost check, add `--limit 1` and use a separate log directory. Extrapolate from observed token usage and provider rates, including any billed reasoning tokens. A one-row run cannot support a comparison. Keep the prompts, versions, settings, failures and spend for each full run. Inspect logs include source text and vote counts. Keep them local.

Use the local path to **one complete** saved run to check coverage and the score without another model call.

```bash
python3 circa_task.py "$TSV" --log "${LOG:?Set LOG to a local circa_votes .eval file}"
```

The reader checks the task name, success, unique IDs, single epoch, prompt match and coverage. A technical failure requires investigation. Never turn a provider outage into a judgment about language ability. Keep repeats in separate files. This task uses its own log reader and does not use the three-axis exporter.

## Score forecasts from another runner

Use `python3 circa_task.py "$TSV" --ids` to list the required IDs. Supply one JSONL file per model and run, with one row per ID. The example uses a placeholder ID.

```json
{"case_id":"circa-EXAMPLE","forecast":[40,10,20,5,15,5,5,0]}
```

```bash
python3 circa_task.py "$TSV" --predictions private/circa-a.jsonl
```

The forecast must be an array of eight nonnegative integers totaling 100, ordered as follows.

1. Yes
2. No
3. Probably yes or sometimes yes
4. Probably no
5. Yes under some conditions
6. In the middle, neither yes nor no
7. Unsure how X will interpret Y’s answer
8. Other

Record an absent model answer as `null`. Do not repair malformed forecasts. The parser rejects prose, Markdown fences, decimals and booleans. Missing IDs, extra IDs and repeated IDs stop the comparison.

For each actual vote, divide forecast counts by 100, subtract one from the probability of the selected category, square all eight differences and sum them. Average over the **actual four or five votes** for that answer. Then average equally across answers. Twenty rows in the full checked release have four votes. All selected rows happened to have five. The tests exercise both denominators.

The CLI reports the invalid count, mean loss on valid forecasts alone and the all-row mean with invalid forecasts assigned the maximum loss of 2. Inspect displays that last number. Lower is better. A confident wrong prediction also costs 2, so examine the invalid count separately. With zero valid forecasts the valid-only mean is unavailable.

**Verification.** The fixed sample, offline baselines and JSONL scoring ran against the local TSV. Four offline tests passed on synthetic fixtures. The optional Inspect test and an always-yes 100-row mock log replay passed. Hosted testing used [version 2 direct forecasts](portability.md).
