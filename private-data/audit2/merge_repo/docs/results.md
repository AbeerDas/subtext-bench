# Reading the same reply in different contexts

**All four hosted systems forecast indirect answers more accurately when the question and setting were visible.** How much of that improvement reflects a real change in meaning? In a separate test of 46 yes/no reversals confirmed by held-back votes, the systems' top choices got both sides right in only 13 to 19 pairs. The narrower success on answer interpretation leaves social judgment and response quality open.

## One question at a time

These results use version 2 direct forecasts, not the initial format checks or the MLX letter diagnostic. A Brier loss of zero is perfect, two is the largest error. Lower is better. Each text receives equal weight after averaging over the individual judgments. Invalid returned forecasts receive two. The [protocol](pilot-protocol.md) and [method checks](comparison.md) give the evidence and limits.

### Indirect answers

200 human-written exchanges, 100 paired replies, 1,000 votes, ten settings. Only the question varies within each pair. Each column predicts the same readers who saw full context. Negative full-minus-reply differences favor more context.

| Model | Reply | Question + reply | Full | Difference [95% interval] | Matched valid rows |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-4.1 mini | .820 | .606 | .591 | −.229 [−.286, −.168] | 200 |
| Claude Haiku 4.5 | .696 | .502 | .516 | −.179 [−.251, −.108] | 200 |
| DeepSeek V4.1 Flash | .804 | .474 | .534 | −.270 [−.353, −.191] | 200 |
| Gemma 4 31B | 1.416 | .480 | .464 | −.952 [−1.107, −.793] | 178 |

All 800 full forecasts were valid. Gemma had 22 invalid reply-only rows and one invalid question-plus-reply row. Its gain remained large on the 178 rows with both full and reply-only forecasts valid (−.861). The intervals resample whole pairs within settings with the observed readers and run held fixed. These are exploratory intervals. They do not establish a general ranking.

Adding the question helped every model. Adding the setting after the question helped only two. The main sample favors stability. In 81 pairs the majority stayed the same, in ten it changed and nine lacked at least one majority. Only three flipped directly between yes and no.

### A harder test of reversals

Two votes per answer screened for opposite answers to different questions. Three **other** votes per answer provided the scores. Of 50 candidate reversals, 46 had opposite yes/no majorities among those three votes. Of 50 controls, 49 kept the same majority. The loss uses all 200 rows, including failed confirmations. The two counts below require both top choices to match the held-back majorities. Tied top choices do not count.

| Model | Correct on both sides of reversal | Correct on both sides of stable control | Full loss |
| --- | ---: | ---: | ---: |
| GPT-4.1 mini | 14/46 | 27/49 | .635 |
| Claude Haiku 4.5 | 15/46 | 40/49 | .444 |
| DeepSeek V4.1 Flash | 13/46 | 34/49 | .542 |
| Gemma 4 31B | 19/46 | 34/49 | .545 |

One Gemma reversal contained an invalid forecast. It counts as a failed pair above (19/45 among complete reversals). Human judgments were held back by vote position. The data cannot guarantee different people across rows. The challenge deliberately seeks shifts and cannot estimate their real-world frequency.

![Accuracy by confirmed reversal and stable majority](../results/reversals.png)

### Emotion attribution

300 constructed CEI scenarios, 60 each for passive aggression, strategic politeness, deflection, mixed signals and irony. Three readers chose an emotion per scenario. They disagreed three ways on 94 cases. Different trios judged each subtype.

| Model | Utterance only | Full | Valid full | Mean top forecast | Actual votes for that choice |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-4.1 mini | 1.035 | .997 | 300 | 47.2% | 17.5% |
| Claude Haiku 4.5 | .965 | .920 | 295 | 34.6% | 21.2% |
| DeepSeek V4.1 Flash | .961 | .946 | 299 | 40.0% | 15.9% |
| Gemma 4 31B | 1.083 | 1.016 | 300 | 53.6% | 22.6% |

**An equal 12.5% on each of eight emotions scores .875, better than every system here**, including on valid outputs only. Each system put more probability on its favorite emotion than the observed vote share supported. The last two columns use valid full forecasts only, averaging observed shares over tied favorites. An independent recalculation on the 294 shared valid rows confirmed that equal probabilities beat every system. Across all 300 cases, every one of the 70 possible near-uniform integer forecasts (four entries at 12 and four at 13) also scored better, with losses from .872 to .879. The question asks which emotion readers would ascribe within the scenario. Detecting whether passive aggression occurred requires a different set of labels and negative controls.

### Perceived sarcasm

256 CSC replies, two per writer, four observers per reply. For 120 replies at most one observer rated sarcasm at least 4/6. For 65 replies at least three did. All 71 two–two splits remain in overall loss. The last two columns show **average probability assigned against the prevailing reading**, rather than counts of wrong classifications.

| Model | Reply | Full | Sarcasm probability on low panels | Non-sarcasm probability on high panels |
| --- | ---: | ---: | ---: | ---: |
| GPT-4.1 mini | .609 | .572 | 34.4% | 35.6% |
| Claude Haiku 4.5 | .570 | .512 | 38.2% | 38.5% |
| DeepSeek V4.1 Flash | .543 | .442 | 27.9% | 33.4% |
| Gemma 4 31B | .587 | .471 | 23.1% | 26.8% |

All forecasts were valid. The two-class uniform reference is .500. These ratings concern observers, not writers’ private intent. Relationships and situations were added together, so this comparison cannot isolate friendship. Repeated situations and shared panels constrain generalization.

## The same words can need either change or restraint

Compare each model’s two forecasts with assigning their average to both questions. The table shows **averaged forecast loss minus separate forecast loss**. Positive favors the distinction. This is a within-pair diagnostic that uses both forecasts and cannot serve as a deployment baseline.

| Model | Primary sample | Screened shifts | Stable controls |
| --- | ---: | ---: | ---: |
| GPT-4.1 mini | −.011 | +.111 | −.017 |
| Claude Haiku 4.5 | −.013 | +.167 | −.012 |
| DeepSeek V4.1 Flash | −.014 | +.153 | −.013 |
| Gemma 4 31B | −.025 | +.176 | −.016 |

Using two separate forecasts helped on the screened shifts but hurt on stable controls and on the original collection overall. Swapping the two forecasts also increased loss on the primary set for every model. Together these results suggest some correctly directed changes plus more variation than the observed panels supported. The groups contain 100, 50 and 50 complete pairs respectively, except 49 complete Gemma shifts. Small panels, answer ordering and the question format can contribute to the pattern.

See the [run history](run-history.md) for spending, model IDs, robustness checks and processing decisions. Preserve the split between forecasting readers, hearing reluctance and writing a considerate reply.
