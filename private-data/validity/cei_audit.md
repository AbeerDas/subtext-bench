# Why equal probabilities beat the raw emotion forecasts

**The forecasts contained useful information, but the models put too much weight on their first choices for these three-reader panels.** A separate calculation reproduced the scores. No error surfaced in the mapping from source columns to scores, prompt assembly, output parser or loss calculation. This audit covers saved forecasts and the released data. It cannot verify how a service handled requests internally.

## Reconstructing the measurement

The audit reads the [five pinned CEI files](https://github.com/jon-chun/cei-tom-dataset-base/tree/ef39daebccc0012cef7fc6970c96fbaac7808050/data/human-gold) by column position and checks the hashes. Only 189 bare scenario IDs occur across 300 cases. Combining subtype and ID gives 300 unique keys. The script places the speaker and listener in their respective fields and extracts exactly three primary-emotion votes per case. It checks the adjudicated label separately. It scores all 900 votes, including the 94 three-way splits.

The prompt asks which primary emotion a reader would attribute to the speaker. The forecast order is anger, anticipation, disgust, fear, joy, sadness, surprise, trust. Rebuilding both views yielded 300 full prompts and 299 distinct utterance-only prompts. One utterance recurs. Every provider file contained each expected hash once. Seven of 2,396 responses summed incorrectly. No forecast was repaired. Across 2,400 scored rows the average of three direct one-hot squared errors agreed with the project calculation within 0.000000000001.

**Whose emotion?** The [CEI datasheet](https://github.com/jon-chun/cei-tom-dataset-base/blob/ef39daebccc0012cef7fc6970c96fbaac7808050/DATASHEET.md) specifies the speaker. An [illustrative annotation interface](https://github.com/jon-chun/cei-tom-dataset-base/blob/ef39daebccc0012cef7fc6970c96fbaac7808050/paper/images/fig5_labelstudio_interface.png) refers to the listener. The illustration alone cannot establish what every annotator saw. Interpret agreement as a match to the recorded votes. A difference in perspective could contribute to apparent overconfidence.

## The role of confidence

All systems gave valid full forecasts on the same 294 scenarios. The table uses only those scenarios. The first percentage is the mean probability of the model's top emotion. The second is the share of individual votes that matched it. Ties share credit equally. Loss is lower when predictions better match the readers.

| Model | Forecast at top choice | Reader match | Raw loss | Blended with uniform | Blended with training frequencies |
| --- | ---: | ---: | ---: | ---: | ---: |
| Claude Haiku 4.5 | 34.6% | 21.1% | 0.9025 | 0.8651 | 0.8572 |
| DeepSeek V4.1 Flash | 40.0% | 16.2% | 0.9406 | 0.8701 | 0.8616 |
| Gemma 4 31B | 53.6% | 22.5% | 1.0145 | 0.8611 | 0.8531 |
| GPT-4.1 mini | 47.1% | 17.7% | 0.9926 | 0.8689 | 0.8625 |

Equal probabilities give **0.8750**. The prompt required integer percentages. All 70 ways to assign four 12s and four 13s also beat every raw model on these rows, with losses from 0.8717 to 0.8787. Predicting just the label frequencies in the four training subtypes gave **0.8687**.

For an example, Gemma's top emotion matched a reader more often than a uniformly random choice would (22.5% versus 12.5%). The model assigned it 53.6% on average. Across all eight categories, the cost of concentrating probability above uniform was 0.269479. Agreement with the observed votes recovered 0.129932. That leaves loss of 1.014547. Each model had positive alignment and a larger concentration cost. Formally, for forecast p and observed vote fractions q, excess loss over uniform is Σ(pᵢ − ⅛)² − 2(Σpᵢqᵢ − ⅛).

## A held-out diagnostic

For each model, hold out one entire subtype and its reader panel. On the other four subtypes, fit a single weight between zero and one that minimizes Brier loss for a blend of the raw forecast and a baseline. Apply that weight to the held-out subtype. Rotate through all five and average the held-out losses by scenario. Repeat with the training label frequencies as the baseline. No held-out labels inform that fold's weight or frequencies.

The uniform blends retained 14–40% of the model probabilities, depending on model and fold. **Every top choice stayed unchanged** and every system's overall loss improved below uniform. The change helped unevenly across subtypes. These blends are secondary continuous-probability diagnostics chosen after seeing the results. Keep the original scores as the primary outcome. Three trained readers per scenario, different panels across subtypes and the generic reader wording limit conclusions about other people. The next check needs a fresh sample and a fixed calibration rule.
