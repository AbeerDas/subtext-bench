# When the writer and four observers disagree

Conversational Sarcasm Corpus, Part 2 · Local analysis of public ratings · 17 December 2026

**Writers rated about 31% of their replies as at least somewhat sarcastic in both roles.** Yet at least three of four outside observers placed the reply on the opposite side of that threshold more often in the best-friend condition (19.4%) than in the colleague condition (15.0%). The difference was 4.35 percentage points using unrounded rates. The speakers imagined these roles. The observers were independent of the original interaction and were not the intended recipients.

This is a descriptive analysis of existing human ratings. No AI predictions, new participants or private messages are involved.

## Reproduce the counts

Download the [non-demographic Part 2 CSV at the revision analyzed](https://github.com/CoPsyN/CSC/blob/3a57046acc10ddc82d9992f7f858b72e8f266ced/data_part2.csv) using **Download raw file**. Keep it outside the repository. From the project root, run these standard-library commands.

```bash
python3 -B -m unittest -v test_public_csc
python3 -B public_csc.py "$HOME/Downloads/data_part2.csv"
```

The [script](../public_csc.py) reads the local file, checks the rating panels and prints aggregates. It flags byte differences from SHA-256 `612f37785daf7968cfa7cb62302af51d22c2856bcce249477bd579bdfb8904d7`. The [tests](../test_public_csc.py) use fictional records.

## Count replies first

The CSV contains **20,464 rows**. Each writer’s self-rating repeats once per observer. Grouping by `global_speaker` and `global_context_name` yields **5,116 written responses** with exactly four distinct evaluators each. The script checks that the role, context, response and writer score are consistent inside each group. The same four evaluators rate each writer’s responses. The 128 panels have 512 distinct evaluators.

The [corpus documentation](https://github.com/CoPsyN/CSC#4-scale-descriptions) describes a six-point scale. For this analysis, scores 4–6 mean “somewhat” or more and 1–3 fall below that threshold. Apply it separately to the writer and to **each** evaluator before counting votes. A 2–2 split remains a tie. A majority requires at least three votes. Keep all responses in the denominator, including ties.

| Observation | Best friend | Colleague |
| --- | ---: | ---: |
| Written responses | 2,560 | 2,556 |
| Writer rated 4–6 | 786 (30.7%) | 793 (31.0%) |
| Individual evaluator ratings of 4–6 | 3,711 / 10,240 (36.2%) | 3,521 / 10,224 (34.4%) |
| Mean writer rating, 1–6 | 2.520 | 2.469 |
| Mean evaluator rating, 1–6 | 2.752 | 2.650 |
| Writer below 4, at least three observers at 4 or higher | 260 | 183 |
| Writer at 4 or higher, at least three observers below 4 | 236 | 201 |
| **Either direction of majority disagreement** | **496 (19.4%)** | **384 (15.0%)** |
| Observers split 2–2 | 445 (17.4%) | 491 (19.2%) |

The difference runs in **both directions**. In the friend condition there are more replies where observers hear sarcasm the writer did not report, and more where the writer reports sarcasm most observers miss. Across both roles 936 replies (18.3%) split the panel evenly. Treating every tie as a match or collapsing all four judgments to an average loses that distinction.

[Table 3 in Jang and Frassinelli’s NAACL 2024 paper](https://aclanthology.org/2024.naacl-long.238.pdf#page=5) reports 1,579 Part 2 replies that writers rated as sarcastic, matching 786 + 793 here. We count individual evaluator ratings above, while Table 3 reports one third-party classification per reply. The [corpus authors](https://github.com/CoPsyN/CSC#5-citations---if-you-use-this-dataset-please-cite-the-following-papers) also request credit for [Jang, Braun and Frassinelli’s 2023 study of close friends](https://escholarship.org/uc/item/1cw1m8bm).

The majority disagreement metric here is our own diagnostic. The [IWCS 2025 study](https://aclanthology.org/2025.iwcs-main.23.pdf) uses a graded alignment measure. Comparing means assumes equally spaced response options. The threshold calculation discards distinctions between mild and strong scores.

## What was actually held fixed?

For the last two rows, compute a rate within each role for each shared unit, subtract colleague from best friend and then average the differences. Each writer or situation gets equal weight regardless of how many replies it contributed.

| Comparison | Writer score difference | Evaluator score difference | Majority disagreement difference |
| --- | ---: | ---: | ---: |
| All replies, pooled by role | +0.051 | +0.102 | +4.35 percentage points |
| Within each of 128 writers | +0.051 | +0.101 | +4.33 percentage points |
| Within each of 27 shared situation texts | +0.122 | +0.106 | +4.69 percentage points |

- **Within writers.** Every writer responded under both conditions with the same panel of observers. No writer answered the same exact situation text under both roles. The situations and replies can change.
- **Within situation text.** The release contains 72 context IDs and 45 distinct exact `context_text` strings. Of those strings, 27 appear in both roles. The writers, panels and replies can change. Exact string matching preserves whitespace and punctuation. The paper describes 40 designed situations, a different counting unit from unique released text strings.
- **Within the same words.** Just nine distinct combinations of exact situation text and exact reply text occur in both conditions. Those repetitions involve different writers. They offer little basis for claiming how an identical reply from the same person would land under a different relationship.

The similar directions across these comparisons are worth following up. The same people, observers and situations recur, so the comparisons share evidence. Treating all 20,464 rows as independent would exaggerate precision. No significance test or causal effect is claimed.

## What this means for Subtext

The [field descriptions](https://github.com/CoPsyN/CSC#3-column-descriptions) define the annoyance items as how annoying each rater found **the situation**. They do not ask whether the reply makes the writer sound irritated. Sarcasm also leaves willingness unanswered. Avoid substituting either variable for the proposed Subtext labels.

A model comparison could ask for two separate predictions on the original items, the probability of a writer rating of 4–6 and the fraction of external observers likely to choose 4–6. Keep ratings and participant identifiers hidden. Score predictions on the same cases and report each role separately. Hold out complete writer panels or entire situation texts according to the intended generalization test. To isolate the effect of a relationship description on the model, use [matched fictional probes](relationships.md) and report prediction changes. The existing human votes apply only to the original case.
