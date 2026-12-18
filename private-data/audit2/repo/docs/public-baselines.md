# Can a simple model get by on the answer alone?

**Yes, on this particular task.** A word-count model using just the answer forecast Circa readers’ judgments better than the same model using both the question and the answer in all ten held-out situations. Its pooled Brier loss was **0.608644**, versus **0.631439** with both fields and **0.723556** for the training-set label frequencies. Lower is better.

These are local measurements on the public [Circa dataset](https://github.com/google-research-datasets/circa). They test how readers interpret indirect answers to yes/no questions. Circa lacks separate ratings for willingness and irritation. These results cannot establish whether a model spots passive aggression or chooses a good response.

## Reproduce the run

Use the original TSV described in [the data audit](public-circa.md). The commands run locally with the Python standard library. They print aggregates without saving examples or trained weights.

```bash
python3 -B -m unittest -v test_circa_baseline
python3 -B circa_baseline.py "$HOME/Downloads/circa-data.tsv"
```

The input for this run had SHA-256 `98454df6b716dd7ff5f83a3db298849f05414688e81c2ee21b8e5a548ed897aa`. It contains 34,268 pairs and 171,320 votes. Twenty pairs have four votes each and 34,248 have five.

## Results by held-out situation

Each row reports loss averaged over the actual reader votes in that situation. “Blocked” counts training rows removed because a question matched the held-out set. Each pair appears in exactly one test fold. Folds are numbered by first appearance in the file.

| Situation | Test pairs | Blocked | Prior | Question | Answer | Both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Visiting | 3,487 | 489 | .707901 | .747664 | .582223 | .610296 |
| Food preferences | 3,210 | 320 | .742634 | .764894 | .598165 | .622392 |
| Buying a home | 3,500 | 260 | .727398 | .788827 | .724325 | .749916 |
| Weekend plans | 3,465 | 580 | .740932 | .774180 | .529895 | .545578 |
| Old neighbors | 3,391 | 460 | .682924 | .694019 | .588701 | .601482 |
| Reading | 3,445 | 90 | .755079 | .812843 | .562130 | .611202 |
| Job change | 3,479 | 100 | .727146 | .757253 | .717174 | .729452 |
| Music | 3,483 | 130 | .740643 | .792388 | .551419 | .580075 |
| Coworkers | 3,452 | 220 | .707253 | .751456 | .624536 | .647738 |
| New neighbors | 3,356 | 640 | .703634 | .720353 | .605232 | .613148 |
| **Pooled votes** | **34,268** | | **.723556** | **.760634** | **.608644** | **.631439** |
| Equal weight per pair | 34,268 | | .723555 | .760633 | .608652 | .631445 |

The size of the gain varies. For weekend plans, the answer alone improves over the prior by 0.2110. For buying a home the gain is only 0.0031. Compare against the prior within each situation because the mix of labels and the amount of reader disagreement vary.

## How the test works

1. **Reserve one situation.** Train on the other nine. Every prediction uses a model that has seen no labels from the held-out situation. A prior fitted to the held-out situation would use the very labels we want to predict, so the prior comes from the training rows only.
2. **Block repeated questions.** Case-fold the text and extract Unicode word sequences with the regular expression `\w+`. Remove a training row if its original or nonempty canonical question matches either normalized form of a test question. Use identical splits for every method. The canonical field is used only for blocking. Paraphrases, recurring answers and writer overlap can remain.
3. **Fit four fixed baselines.** Each training pair contributes one unit of weight, divided across the eight strict labels in proportion to its votes. A 3–2 split contributes 0.6 to one class and 0.4 to the other. Keep ties and minority judgments. Use one pseudocount per class for the prior, and one per vocabulary word per class for multinomial naive Bayes. Learn separate word frequencies for questions and answers from training text. Ignore unseen words. No settings were tuned on test results.
4. **Forecast a distribution.** The question-only and answer-only models add their field’s word evidence to the log prior. The combined model adds both fields’ evidence to one copy of that prior. Normalize across the eight labels. This approach counts word occurrences and has no feature linking a specific question to its answer.
5. **Score each reader.** For each label, subtract 1 from its predicted probability if that reader chose it, otherwise subtract 0. Sum the eight squared differences. The unscaled multiclass Brier loss runs from 0 to 2. The main row weights each individual vote equally. The second average weights pairs equally. Neither is classification accuracy.

## What to test next

A model can learn that certain words tend to signal a yes or a no and still miss how an answer relates to the question. The combined baseline assumes independent word evidence, so adding question words can make its forecasts worse. This is a reason to include an answer-only comparison when testing stronger models. It gives no evidence that removing context would improve those models.

For a future comparison, give each system the same test rows, the same eight choices and the same scoring rule. Keep forecast failures visible. The [original paper](https://aclanthology.org/2020.emnlp-main.601/) also reports classification results under different settings. Those numbers use different targets and metrics. The ten folds here share training data, and many test rows share questions. Treat the table as descriptive evidence and avoid counting 171,320 votes as independent conversations.
