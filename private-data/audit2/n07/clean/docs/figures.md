# How to read the figures

**Does seeing the question help a model predict readers’ votes?** Start with this comparison. Show each model in the same order throughout. Keep the model version, prompt version, valid responses and denominator visible. Separate direct forecasts from the local letter-choice diagnostic. [Stanford HELM](https://crfm.stanford.edu/2022/11/17/helm) motivates comparing systems on common inputs and exposing gaps in coverage.

## Circa · one dot and interval per model

Plot **full minus answer-only Brier loss** on a shared horizontal axis with a zero line. Label the left side “context helped” and the right side “context hurt.” Print the estimate and interval beside each row. Show the three absolute losses separately so readers can see what changed when the question and then the setting were added.

Resample the 100 intact pairs within ten settings. Show the central 95% of 10,000 bootstrap draws, seed 42. This describes sensitivity to pair selection with readers and runs held fixed. An interval crossing zero leaves the direction uncertain. Comparing two models requires a paired difference between them. Overlap of separate intervals cannot answer that question. See [Miller, §§2.2 and 4.2](https://arxiv.org/html/2411.00640v1) and the [pilot protocol](pilot-protocol.md).

Show the 81 stable majorities, 10 changes and 9 cases lacking a majority on at least one side. Give any deliberately selected reversal challenge its own panel and denominator. The swap check uses the opposite direction convention. Higher swapped-minus-matched loss indicates better alignment with the correct question.

## Human disagreement · keep the votes visible

For a fictional worked example, align observed vote counts and forecast percentages by category on one 0–100% scale. Use separate symbols and direct labels. “Three readers split across three choices” conveys information that a single winning label loses. [LeWiDi 2025](https://aclanthology.org/2025.nlperspectives-1.16/) distinguishes forecasting a distribution from predicting individual people.

- **CEI** · Show five subtype rows, each with 60 scenarios. The outcome is emotion attribution. Different reader panels limit subtype comparisons.
- **CSC** · Show overcalling and missed sarcasm separately. Label how forecasts were thresholded or averaged. Keep the 71 tied panels in overall scoring and display their count beside the directional diagnostics.
- **Across tasks** · Label multiclass Brier loss 0–2, lower is better. The uniform reference is 0.875 for eight choices and 0.500 for two. Preserve a common scale within each comparison. Reader disagreement and label spaces differ across tasks, so omit a combined EQ rank.

Include an adjacent values table for accessibility. Mark incomplete runs as unavailable. Display invalid counts next to both penalized and valid-only loss. A small gap in the table alone cannot establish a reliable ordering. See [research on ranking uncertainty](https://arxiv.org/abs/2607.16259).
