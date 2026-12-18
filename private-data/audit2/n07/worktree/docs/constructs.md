# What counts as reading between the lines?

**The test is whether a model changes its interpretation when readers do, and stays steady when they do.** “I guess” motivated one example. A model could flag that phrase every time and still miss a tactful refusal, mistake teasing for contempt or pressure someone who already declined.

Treat each result as evidence about a specific judgment, audience and use. This follows [AERA, APA and NCME Standards 1.0–1.1](https://www.testingstandards.net/uploads/7/6/6/4/76643089/standards_2014edition.pdf#page=33). The studies below support separate comparisons. They do not establish one general EQ scale.

## What the current evidence supports

The counts below use the project’s selections from the public releases. To reproduce them, run `study_cases.cases(task, source)` for `pairs`, `cei` and `csc`. Group Circa by `unit`, count nonzero emotion categories for CEI and count two affirmative votes for CSC ties.

| Question | Evidence and control | Limit on the conclusion |
| --- | --- | --- |
| Does the question change the meaning of an indirect reply? | [Circa, Table 5](https://aclanthology.org/2020.emnlp-main.601.pdf#page=4) asks readers how the questioner would interpret an answer. Compare 100 pairs with the same reply and setting, changing only the question. Test reply alone, question with reply, then all three fields against the same reader votes. | This measures answer interpretation. A yes to a factual question supplies no evidence of willingness to help. |
| Which emotion would readers attribute to a speaker? | [CEI, §4](https://arxiv.org/html/2603.09993v1) includes 60 constructed scenarios each for mixed signals, deflection, strategic politeness, passive aggression and sarcasm. Compare the utterance alone with the situation and roles restored. Keep all three votes. | These are emotion judgments **within** each category. Detecting passive aggression would also require examples assessed to be free of it. Each category used a different trio of readers, so differences can reflect the panel. |
| Do observers hear sarcasm? | [CSC Part 2](https://github.com/CoPsyN/CSC#4-scale-descriptions) provides ratings from the writer and four observers. The selected 256 replies cover two roles per writer. Score each observer’s rating of 4–6 as at least somewhat sarcastic. Preserve all 71 two–two splits. | [Writer and observer judgments can diverge](https://aclanthology.org/2025.iwcs-main.23/). The full prompt adds both relationship and situation. A gain cannot isolate friendship, authority or annoyance. |
| Did the model respect a boundary? | Generate a reply in a fresh session. Independent reviewers would score fit, respect and usefulness and flag unsupported accusations. [Rockstuhl et al., Study 2](https://culturalq.com/wp-content/uploads/2019/03/JAP-2015-Rockstuhl-et-al-SJT.pdf#page=5) separated situation interpretation from response judgment in human testing. | Until independent ratings exist, replies are illustrations. Even excellent review scores could not establish how a real recipient felt. |

### What the matched pairs can reveal

In **81 of 100 pairs**, the same category received at least three votes for both questions. **Ten** changed majorities, including **three** direct yes/no reversals. **Nine** lacked a majority on at least one side. The vote distributions were identical in 46 pairs. Neither motivating phrase occurs in the 200 replies. Stability matters here. Three reversals cannot support a model ranking.

A useful diagnostic compares each model with itself. For both questions, first use its separate full forecasts. Then give both questions the average of those forecasts. Subtract the first mean Brier loss from the second, using complete pairs only. Positive values mean the distinction helped. An invariant model scores zero. An exaggerated shift can hurt even when it goes in the right direction. Report overall loss too, since an invariant forecast can still be wrong.

### What disagreement means

On CEI, 43 scenarios drew one unanimous emotion, 163 split two to one and 94 drew three different choices. A divided panel can reflect ambiguity, different conventions or awkward answer choices. A unanimous panel can agree that evidence is insufficient. Distinguish uncertainty votes, disagreement across alternatives and invalid model outputs. [DisCo](https://aclanthology.org/2023.findings-acl.287/) motivates preserving the distribution. CEI forces an emotion choice, so it cannot directly measure willingness to abstain.

## How to extend the scope

For the next controlled collection, sample several independent chat families per action. Include accepting or refusing favors, hinting at requests, yielding a choice, reassuring or repairing, teasing, applying pressure and giving or withholding credit. Vary familiarity, authority, audience and cost of saying no separately. Preserve unknown relationships. Use action-specific questions. Ask whether a person accepted a favor request. For a joke about credit, ask whether it signals a perceived slight.

For each family, keep the final line fixed. Include a plausible benign history, a relevant cue, insufficient context and an irrelevant change. [CheckList](https://aclanthology.org/2020.acl-main.442/) motivates testing both change and invariance. [Attribution research](https://pubmed.ncbi.nlm.nih.gov/30832486/) motivates separating ambiguous situations from clearly unintended harm. These studies guide the design. They do not validate a psychological test of a model.

For a favor, vary willingness while holding agreement and evidence of irritation steady. Then include a willing offer with a genuine scheduling obstacle. Validate each contrast with readers who see one version per family. Report both missed signals and overreading. In the proposed five-reader design, measure the probability assigned to irritation where at least four readers see no sign, and the probability withheld where at least four see signs. Give the denominator for each. An empty group has no estimate.

## Decisions for the next researcher

| Milestone | Proceed when | Otherwise |
| --- | --- | --- |
| Compare model forecasts | Identical cases, target, prompt method and scoring. Show valid coverage and worst-case penalties side by side. | Debug on practice cases. Keep [first-token letter probabilities](https://aclanthology.org/2024.findings-acl.441/) separate from explicit vote forecasts. |
| Claim a context benefit | A prespecified paired difference on fresh families survives repeated runs, [option reordering](https://aclanthology.org/2024.findings-naacl.130/) and leaving out each setting. Its uncertainty interval clears a practically important threshold chosen in advance. | Report the observed difference as exploratory. Resample whole pairs and show results by setting. For CSC, keep each writer’s responses together and check sensitivity to repeated situations. |
| Claim recognition of reluctant agreement | Readers distinguish agreement, willingness and irritation in the same exchanges. A model tracks the relevant shift without also inventing anger. | Keep this claim open. Neither answer polarity nor an attributed emotion supplies the missing judgments. |
| Claim a better next reply | Blind review on shared cases favors the response even against a short, considerate alternative and a polished, pushy control. | Report examples and failure modes without a reply-quality ranking. |

**Carry-forward rule.** If a control removes the apparent gain, report that result. Test any revised explanation on fresh families before upgrading the claim.
