# Circa replication audit

**Both label sets reproduce exactly. A random split would make almost every test question familiar.** Circa has 34,268 pairs but only 3,431 questions when counted within settings. Holding out new replies to familiar questions and holding out entire settings answer different research questions.

We independently read [the public Circa TSV](https://github.com/google-research-datasets/circa) as UTF-8 with literal tabs and kept the string `NA`. The eight columns contain 34,268 distinct IDs. The file SHA-256 is `98454df6b716dd7ff5f83a3db298849f05414688e81c2ee21b8e5a548ed897aa`. All calculations below use the public release. The original model runs and split assignments were unavailable in the TSV.

## Run the audit

Download `circa-data.tsv` from the [authors’ repository](https://github.com/google-research-datasets/circa) and keep it outside this repo. From the repo root, run the following commands, adjusting the path if needed.

```sh
python3 -B circa_audit.py "$HOME/Downloads/circa-data.tsv"
python3 -B -m unittest test_circa_audit
```

[circa_audit.py](../circa_audit.py) uses the Python standard library and local helpers. It prints aggregate JSON and makes no network or model calls. Compare the checksum first. The `strict` and `relaxed` sections show label checks, agreement and split expectations. Each `expected_overlap` section appears only when the eligible count matches that paper split. The `repetitions` and `blocking` sections cover exact matches and normalized question clusters respectively. The [tests](../test_circa_audit.py) use invented inputs and verify the overlap formula by enumerating a small example.

## Reconstructing the reader labels

Split `judgements` on `#`. For strict labels, count the eight original options. For relaxed labels, first map probable or occasional yes to yes, probable no to no, and unsure to middle. Preserve conditional yes and Other. In both schemes require at least three votes, otherwise return `NA`. Compare each result with `goldstandard1` or `goldstandard2` respectively.

**Zero mismatches in 68,536 comparisons.** The columns headed “paper” come from [Louis, Roth & Radlinski, Tables 7–8, p. 5 of the PDF](https://aclanthology.org/2020.emnlp-main.601.pdf#page=5). The other columns come from the votes. Dashes mark categories merged before counting.

| Majority | Strict paper | Strict recomputed | Relaxed paper | Relaxed recomputed |
| --- | ---: | ---: | ---: | ---: |
| Yes | 14,504 | 14,504 | 16,628 | 16,628 |
| No | 10,829 | 10,829 | 12,833 | 12,833 |
| Probably or sometimes yes | 1,244 | 1,244 | — | — |
| Conditional yes | 2,583 | 2,583 | 2,583 | 2,583 |
| Probably no | 1,160 | 1,160 | — | — |
| Middle | 638 | 638 | 949 | 949 |
| Unsure | 63 | 63 | — | — |
| Other | 504 | 504 | 504 | 504 |
| No majority | 2,743 | 2,743 | 771 | 771 |
| **Total** | **34,268** | **34,268** | **34,268** | **34,268** |

Two release details matter for replication.

- The authors describe five judgments per pair. **34,248 pairs have five and 20 have four**, totaling 171,320 votes. For the 20, strict counting yields eight yes, six no, two conditional yes, two probable yes, one Other and one without a majority. Relaxing the labels moves both probable yes cases and the split case to yes. Keep all 20 to reproduce the published tables. Divide by the actual vote count when estimating response distributions.
- The [README](https://github.com/google-research-datasets/circa#readme) omits Other from its list. [Table 5](https://aclanthology.org/2020.emnlp-main.601.pdf#page=4) includes it. Other accounts for 2,361 votes across 830 pairs, including 504 majorities. Dropping it would change the target.

As a separate agreement check, on the 34,248 five-vote pairs alone, observed pairwise reader agreement was 71.53% strict and 85.25% relaxed. We averaged the fraction of the ten reader pairs voting alike within each item. Subtracting expected agreement from pooled label frequencies and dividing by one minus that expectation gives Fleiss’ κ of 0.6060 and 0.7636. Both round to the authors’ §3.7 figures of 0.61 and 0.76. The agreement check cannot identify how they handled the 20 shorter rows.

## How much does a random split repeat?

For the paper’s [matched split, PDF p. 6](https://aclanthology.org/2020.emnlp-main.601.pdf#page=6), removing strict unsure, Other and no majority leaves 30,958 pairs. Removing relaxed Other and no majority leaves 32,993. The totals equal the published train, development and test sums. Requiring five votes would instead yield 30,940 and 32,974.

We calculated **expected overlap under uniform random assignment of pairs** at those sizes. The actual split IDs are unknown. A match uses literal strings, including punctuation and case.

| Eligible set | Train | Test | Expected test rows with same setting and question in train | Also same answer |
| --- | ---: | ---: | ---: | ---: |
| Strict, six classes | 18,574 | 6,192 | 6,183.2 (99.86%) | 37.1 (0.60%) |
| Relaxed, four classes | 19,795 | 6,599 | 6,590.8 (99.88%) | 40.5 (0.61%) |

To reproduce this expectation, group the eligible rows by the matching fields. For a test row in a group of size `k`, there are `k − 1` related rows among the remaining `N − 1`. A training set of size `T` avoids all of them with probability `choose(N − k, T) / choose(N − 1, T)`. Subtract from one, average across rows, then multiply by test size. A familiar question can still receive a genuinely new reply. These counts alone cannot establish a gain in model accuracy.

## Repetitions across the full release

The [paper’s 3,431 questions](https://aclanthology.org/2020.emnlp-main.601.pdf#page=2) match the number of distinct setting–question combinations. Of these, 3,392 have ten replies, 36 have nine and three have eight. In the table, a shared row has at least one exact match in a different setting. Each such row counts once.

| Matching fields | Distinct keys | Keys shared across settings | Rows sharing those keys |
| --- | ---: | ---: | ---: |
| Question | 3,345 | 75 | 1,609 |
| Answer | 30,323 | 1,041 | 3,897 |
| Question and answer | 34,071 | 22 | 45 |

Even including setting, question and answer together yields only **34,094 distinct inputs**. The 163 repeated input groups contain 337 rows. In 30 groups the strict labels differ, including 18 involving no majority. In ten groups the relaxed labels differ, including five involving no majority. There are also 81 pairs of rows identical in every field except ID. The file cannot establish why these repeat. Preserve them for replication, keep identical inputs together when splitting, and check sensitivity to giving each distinct input equal weight.

## What to hold out and resample

The [local baseline](../circa_baseline.py) holds out each of ten settings and excludes training rows that share either form of a held-out question. Case-fold both `question-X` and `canquestion-X`, extract sequences of `\w+` tokens, and ignore empty sequences. Ten rows lack canonical tokens. Before exclusion 2,299 test rows have a question match across settings. The filter removes 3,289 training-row appearances across ten folds, ranging from 90 to 640 per fold. A row can be excluded in several folds. After filtering, 4,350 test rows still share answer tokens in the same order with a training reply. Familiar reply wording remains part of this task.

For uncertainty, connect rows sharing either normalized question form and take connected components, so chains of matches stay together. That yields **3,241 candidate question clusters**, 89 spanning multiple settings. The largest has 120 rows. Resample clusters together for paired comparisons and show all ten setting results. These counts describe repeated prompts. The release lacks the participant identifiers and longitudinal histories needed to count independent people, relationships or real-world stories.
