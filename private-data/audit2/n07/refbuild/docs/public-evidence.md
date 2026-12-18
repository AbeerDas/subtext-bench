# Which model reads an indirect answer best?

**The ranking flips when every answer type gets equal weight.** On Circa’s six-class test, the lowest-accuracy model among four systems given both the question and answer had the highest average F1 across the six classes. Another choice, merging tentative answers into definite ones, gave 71.9% of previously split cases a majority label without collecting another vote.

This is a secondary analysis of [Louis, Roth & Radlinski, EMNLP 2020](https://aclanthology.org/2020.emnlp-main.601/). The calculations below use published tables. A [separate audit](replication-audit.md) checks the labels against the public release. We did not rerun the paper’s models or collect new ratings. The original task asks how someone would interpret an indirect answer to a yes/no question. It measures one aspect of subtext. Someone can agree reluctantly to do a favor, so the results cannot establish willingness or irritation.

## 1. The choice of metric changes the winner

**Published inputs.** [Table 10, PDF p. 9](https://aclanthology.org/2020.emnlp-main.601.pdf#page=9) reports matched test accuracy and F1 for each class. The [split description, PDF p. 6](https://aclanthology.org/2020.emnlp-main.601.pdf#page=6) gives 6,192 strict test pairs. All ten social settings were represented in training. The authors excluded cases without a majority and those labeled unsure or other.

Accuracy gives each test pair equal weight. F1 balances precision (how often a prediction is correct) and recall (how often the model finds a case of that type). Macro-F1 gives each class equal weight. This makes mistakes on less frequent answers easier to see.

| BERT system | Accuracy (%) | Yes | Probably yes | Conditional yes | No | Probably no | Middle | Our macro-F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MNLI-YN | **84.8** | 89.8 | 51.8 | 89.8 | 86.6 | 18.0 | 41.3 | 62.88 |
| YN | 84.0 | 88.7 | 49.9 | 90.2 | 85.4 | 18.6 | 42.6 | 62.57 |
| BOOLQ-YN | 83.4 | 88.2 | 51.2 | 89.1 | 84.5 | 22.1 | 43.7 | 63.13 |
| DIS-YN | 83.3 | 87.9 | 50.2 | 90.5 | 84.1 | 21.2 | 50.8 | **64.12** |

**Our arithmetic.** The six middle columns are the paper’s class F1 scores on a 0–100 scale. For DIS-YN their sum is 384.7, giving 384.7 ÷ 6 = 64.12. For MNLI-YN the sum is 377.3, giving 377.3 ÷ 6 = 62.88. DIS-YN trails by 1.5 accuracy points but leads by about 1.23 macro-F1 points, calculated before rounding. Its 9.5-point advantage on Middle alone exceeds its net 7.4-point advantage summed across classes. On just the other five classes MNLI-YN leads by 2.1 ÷ 5 = 0.42 points. The five-class comparison is a sensitivity check. Keep Middle in the main analysis.

**How much did the question help?** On this same strict test, the authors’ answer-only BERT-YN scored 77.8% accuracy. Including the question raised it to 84.0%, a 6.2-point gain. Middle F1 rose from 26.9 to 42.6, while Conditional yes stayed at 90.2 to reported precision. These systems saw different inputs during training. This comparison says nothing directly about the value of adding earlier chat history.

**Limits.** These macro-F1 values are reconstructed from scores rounded to a tenth. Ordinary rounding could move each mean by about 0.05 points, too little to explain the reversal. Sampling uncertainty is a separate issue. Table 10 gives neither paired predictions nor the per-class confusion counts needed to estimate uncertainty in the macro-F1 gap. The paper’s significance tests concern specific accuracy comparisons. They do not test this ranking reversal.

## 2. A broader label can conceal a split vote

**Published inputs.** [Sections 3.5–3.7 and Tables 7–8, PDF p. 5](https://aclanthology.org/2020.emnlp-main.601.pdf#page=5) cover the full 34,268 pairs. The authors describe five votes per pair. The public file has 34,248 pairs with five votes and 20 with four. Both published label distributions reproduce exactly. A majority requires at least three votes. The relaxed scheme pools probably yes or sometimes yes with yes, probably no with no, and unsure with middle. Conditional yes stays separate.

**Our arithmetic.** Pooling categories cannot destroy an existing majority. Subtracting the strict majorities that feed each relaxed category therefore recovers how many previously split pairs gained a majority.

| Relaxed majority | Published relaxed count | Published strict counts feeding it | Newly assigned by pooling |
| --- | ---: | ---: | ---: |
| Yes | 16,628 | 14,504 + 1,244 | 880 |
| No | 12,833 | 10,829 + 1,160 | 844 |
| Middle | 949 | 638 + 63 | 248 |
| Conditional yes | 2,583 | 2,583 | 0 |
| Other | 504 | 504 | 0 |

The three gains sum to 1,972, exactly the decline from 2,743 to 771 pairs without a majority. That resolves **1,972 ÷ 2,743 = 71.9%** of strict majority failures under the coarser rule. The underlying readers did not change their minds.

Of the 29,461 relaxed yes/no labels, only 14,504 + 10,829 = 25,333 already had a majority for the exact definite answer. The remaining **4,128 ÷ 29,461 = 14.0%** comprise 2,404 pairs with a tentative majority and 1,724 pairs with no strict majority. This is a deterministic result for the published corpus. It does not give the prevalence of hesitation in ordinary messages.

## How to replicate with public data

1. **Verify the count identity first.** Use the [archived Circa release](https://github.com/google-research-datasets/circa), record the commit and checksum of `circa-data.tsv`, and keep it local. Preserve literal missing-majority codes. Split `judgements` on `#`, count four- and five-vote rows separately, apply each scheme before counting majorities and compare with `goldstandard1` and `goldstandard2`. Cross-tabulate only the counts. Investigate mismatches before interpreting them.
2. **Recompute the rankings.** Average the six printed F1 values per row above. For a fresh local BERT comparison, follow [§6.1](https://aclanthology.org/2020.emnlp-main.601.pdf#page=8) and [Appendix A](https://aclanthology.org/2020.emnlp-main.601.pdf#page=11). The public eight-column schema gives no original split IDs. Without those IDs and matching checkpoints, label any new run an independent replication. Preserve the same held-out pairs across systems.
3. **Test generalization separately.** Hold out a whole social setting at a time. Exclude training examples that share a held-out question, save per-class counts and report both accuracy and macro-F1. With predictions available, resample question groups together across models and recompute the metric difference per draw. Also retain all available reader votes so a system that predicts disagreement can receive credit.

For Subtext, the consequence is practical. Keep tentative and conditional answers visible, show errors by class, and report how often an apparently decisive label depends on the pooling rule. Circa alone cannot establish whether a model mistakes reluctance for irritation.
