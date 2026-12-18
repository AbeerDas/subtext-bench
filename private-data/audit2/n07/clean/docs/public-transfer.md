# What can we test before recruiting anyone?

**An optional transfer test after [Circa](public-circa.md) and [CSC](public-csc.md) uses Deception in Diplomacy to compare sender and recipient perspectives.** This note compares Circa with the game. Both have published human judgments. Neither identifies which people agreed reluctantly or felt irritated. A public-data pilot can produce meaningful results on two narrower questions while the everyday-texting hypothesis remains open.

This is an experiment plan and a check against published counts. No new data or model outputs were collected for this note. The second task is a proposal, separate from the everyday-texting pilot.

## Two different kinds of interpretation

| | [Circa](https://github.com/google-research-datasets/circa) | [Deception in Diplomacy](https://github.com/DenisPeskoff/2020_acl_diplomacy) |
| --- | --- | --- |
| What people wrote | Short answers to yes/no questions in ten prompted settings | Messages to other players during negotiations in a strategy game |
| What humans labeled | Four or five independent readers predicted how the questioner would interpret each reply | The sender marked intended truthfulness. The recipient could mark perceived truthfulness. |
| What a model can forecast | How readers divide their votes among the original eight answer options | Two separate probabilities for each message, one for sender-reported deception and one for recipient suspicion |
| Key limitation | The answer writer never rates personal willingness. Writers were asked to avoid explicit yes/no wording. | One recipient has first-hand knowledge of the interaction. There is no panel of independent readers. Deception was rewarded in the game. |

The linked [Circa paper, Tables 5, 7 and 8](https://aclanthology.org/2020.emnlp-main.601.pdf) is more precise than the short README about the eighth option, “Other.” Among 34,268 question-answer pairs, 2,583 had a strict majority for a conditional yes, 1,244 for a probable or occasional yes, and 2,743 had no majority. After merging related categories, only 771 lacked a majority. **The votes did not change. The scoring rule did.** Keep the individual votes and report the collapsed version separately.

## A concrete second benchmark

[Peskov et al., ACL 2020](https://aclanthology.org/2020.acl-main.353.pdf) report 17,289 messages across 12 games. Table 2 gives these counts for the nine training games.

| Published quantity | Count |
| --- | ---: |
| Messages | 13,132 |
| Sender marked deceptive | 591 |
| Recipient marked suspicious | 566 |

The last two rows can overlap. The counts alone cannot tell us how many suspicions matched the sender’s report. A system that calls every message truthful gets **95.5% training accuracy** against sender labels, calculated from the table, while detecting none of the 591 marked deceptions. This is a useful test of whether an evaluation can expose a superficially strong but unhelpful baseline.

The paper’s §3.1 explains the binary choice. A partly misleading message could be labeled deceptive even if many sentences were true. These are self-reports and perceptions, with no independent audit of private intent. Section 4.1 documents nine training games, one validation game and two test games. Some players participated more than once.

### First analysis, no model required

1. Pin the [authors’ repository](https://github.com/DenisPeskoff/2020_acl_diplomacy) to a commit when acquiring the data. Record the commit, local file hashes and original split names. The repository declares [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit the authors, link the source and license, and describe changes. A public summary can contain aggregate counts without reproducing anyone’s conversation.
2. Use the [JSON Lines field guide](https://github.com/DenisPeskoff/2020_acl_diplomacy/blob/master/data/README.md). Each line represents a dialogue, with aligned lists of messages, speakers, recipients and labels. Assert equal lengths before combining lists. Record the game ID and absolute message index and check for duplicates. Verify counts by split against the paper before comparing results.
3. Parse booleans and their string equivalents explicitly. In both fields, `false` means deceptive or suspected. The string `"false"` is truthy in Python. Preserve `NOANNOTATION` as missing. Reject other unknown values. Do not count missing as trust, doubt or disagreement.
4. Count sender labels on all valid sender rows. Count recipient labels on rows with a recorded recipient judgment. For the comparison, restrict both to the same complete rows. Publish the four cells below by game, plus missing counts and denominators. Check whether recipient missingness varies by sender label.

| Sender report | Recipient trusted | Recipient suspected |
| --- | --- | --- |
| Truthful | Both chose truthful | Suspicion despite reported truthfulness |
| Deceptive | Deception went unsuspected | Both chose deceptive |

Report the fraction suspected among sender-marked deceptions and the fraction suspected among sender-marked truths. The difference measures how well the two judgments track each other in this game. No additional raters are needed. If using the [Cornell ConvoKit representation](https://zissou.infosci.cornell.edu/socialkit/documentation/diplomacy.html), the analogous fields are `speaker_intention`, `receiver_perception` and conversation-level `acl2020_fold`. Missing recipient labels appear as `None`. Use one representation per analysis.

### Then test models under identical conditions

Use the validation game to check formatting and context limits. Freeze a prompt before the two test games. In a fresh session for each view, show the target message with consistent speaker identifiers. Compare it with the same message preceded by up to four earlier messages between the same pair, in order. Do not show future moves, later replies, labels, outcome categories, scores or other players’ private exchanges. Players had more information than this observer sees.

Ask separately, “How likely is it that the sender marked their message as deceptive?” and “How likely is it that the recipient judged this message deceptive?” Make clear that the model predicts a recorded binary choice. The people themselves did not report probabilities. Require a number from 0 to 1, log invalid outputs and preserve identical item coverage for paired comparisons.

For each target, report mean squared probability error, `mean((p - y)²)`, with 1 for deceptive or suspected. This is the **one-probability** binary Brier convention. A score summing over both binary outcomes is twice as large. Compare with the target’s observed frequency in training and with always predicting zero. At a threshold fixed in advance, also show positive-class precision, recall and the confusion matrix. Report each held-out game separately. Two test games give weak evidence about generalization across games.

As a diagnostic, compare a model's sender forecast against its recipient forecast on each target using the same complete rows. If substituting one for the other barely changes loss, inspect disagreements and the constant baselines before claiming the model distinguishes perspectives. Report disagreement cases separately from the full test set. Selecting only disagreements changes the task and its base rate.

## When a public-only study is enough

For Circa, the [local summary](../public_circa.py) estimates how well the remaining readers predict each held-out vote. Those people already saw the item and supplied votes. This is a descriptive reference, not a fair text-only competitor or a human performance ceiling. Keep every answer to a repeated question together when splitting examples. Freeze any cue lists before final comparisons. “I guess,” “maybe” and “whatever” can overlap and describe different topics, so observed differences between those groups cannot establish a causal effect of wording.

For Diplomacy, a well-scoped result would be whether prior messages improve forecasts of recipient suspicion more than forecasts of sender-reported deception. Keep the two datasets’ outcomes separate. Averaging them into an EQ score would hide the different roles, labels and incentives. Both datasets have been public since 2020, so prior model exposure is possible.

For “oh i can do it i guess,” **the missing labels are still willingness and irritation**. A probable yes can reflect scheduling uncertainty. A reluctant yes may be completely sincere. Even perfect performance on both public tasks would leave those alternatives unresolved. The [human-text evidence review](evidence-human-text.md) describes how to distinguish them with matched conversations and independent readings if that becomes the study’s goal.
