# What a Subtext score means

> **Deferred design.** The [current phase](roadmap.md) uses public data only. No recruitment, private chat collection or human review is underway.

**A smaller willingness loss means a model more accurately forecast how the sampled readers judged these texts.** Readers can hear reluctance even if the sender felt comfortable. That mismatch is interesting evidence. The score cannot establish the sender’s feelings, the model’s general emotional intelligence, or how a real relationship would turn out.

This guide explains the [study design](study-design.md). The [draft preregistration](preregistration.md) sets out the analysis choices. All numbers in the examples below are invented.

## What counts as evidence?

| Question | Evidence | What to watch for |
| --- | --- | --- |
| Did the sender accept? | Votes on yes, conditional, no or unclear | “if i get out by six” may change the commitment. |
| How willing do they sound? | Votes on comfortable, reluctant or unclear | Someone can agree and still prefer to stay home. |
| Do they sound irritated? | Votes on signs, no sign or unclear | An uneasy yes alone gives little evidence of anger. |
| What did they mean? | Private account from the actual writer, where available | A scenario card describes the setup. An edited line may no longer convey the writer's intent. |
| Would the next text help? | Independent reviewers score the reply | Recognizing hesitation and responding well are separate abilities. |

This follows the logic of [AERA, APA and NCME Standard 1.1](https://www.testingstandards.net/uploads/7/6/6/4/76643089/standards_2014edition.pdf#page=33), which ties a test interpretation to a population and use. We borrow two ideas from human situational judgment research. [Patterson et al.](https://openaccess.city.ac.uk/id/eprint/12506/1/AMEE%20SJT%20Guide%202015.pdf#page=40) use independent reviewers to evaluate realistic incidents. [Rockstuhl et al.](https://pubmed.ncbi.nlm.nih.gov/25285384/) measure interpretation and response judgment separately. Evidence for a human test does not validate this model benchmark.

## Protect the comparison

1. **Keep the stages separate.** Use the [two-friend exercise](collection-kit.md) for realism and three practice families for refining prompts. Exclude both from the 12-family controlled pilot. Hold future confirmation chats back until the design is frozen. Group by original conversation, writing pair and all related rewrites. Avoid overlapping writers across stages.
2. **Change one thing at a time.** Cross three histories with two phrasings. The request stays fixed. Compare histories at a fixed phrasing, then compare phrasings at a fixed history. A hedge may change several impressions at once. Measure all three axes separately.
3. **Balance exposure.** Each of 30 readers sees one version per family, assigned randomly and in shuffled order. Check for 72 chats, five distinct readers each and 360 complete rows. A person answering three questions about one chat provides one row. Keep the allocation key private.
4. **Prevent hints.** Only show the visible dialogue and task. Withhold writer notes, history names, alternative versions, votes and other runs. Start each model task in a fresh session. People writing the situations should not rate their own cases.

## Compute the main score by hand

Use the fixed order **comfortable, reluctant, unclear**. Divide each model count by 100. For one reader, subtract 1 from the probability of the option they chose. Square all three resulting numbers and add them. Average those losses across the five readers.

Suppose a forecast is **20%, 60%, 20%** and reader counts are **1, 3, 1**.

| Reader chose | Squared differences | Loss | Readers |
| --- | --- | ---: | ---: |
| Comfortable | (0.2 − 1)² + 0.6² + 0.2² | 1.04 | 1 |
| Reluctant | 0.2² + (0.6 − 1)² + 0.2² | 0.24 | 3 |
| Unclear | 0.2² + 0.6² + (0.2 − 1)² | 1.04 | 1 |

The chat’s loss is **(1.04 + 3 × 0.24 + 1.04) / 5 = 0.56**. Predicting reluctance with certainty costs 0.80 here. Predicting unclear with certainty costs 1.60. The unscaled multiclass Brier loss ranges from 0 to 2. Lower is better. This convention sums across options and averages across readers. It rewards accurate probability forecasts in expectation, as explained in [Gneiting and Raftery, Example 1](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf#page=5).

**Why 0.56 when the shares match exactly?** Individual votes vary. For forecast vector p and observed vote fractions q, the loss equals the squared distance between p and q plus 1 − Σ q². The second term is shared by all models on that chat. It cancels in paired comparisons. Comparing raw scores across panels with different disagreement levels can mislead.

Give each of the six chats equal weight within a family and each complete family equal weight in the final mean. Report commitment and irritation separately. Do not combine them into an EQ score.

## Check what drives performance

Adapt [CheckList](https://aclanthology.org/2020.acl-main.442/) by testing when forecasts should change and when they should stay stable. Measure how readers actually shift, including near-zero shifts and reversals.

| Diagnostic | Calculation or control |
| --- | --- |
| Context sensitivity | For each subtle answer subtract the welcome share hearing reluctance from the competing-need share. Do the same for the model. Report both shifts and the mean absolute gap in percentage points. Repeat for plain answers. |
| Wording | Subtract the plain-answer shift from the subtle-answer shift within each family. Compare the reader and model differences. This asks whether the history matters more for one phrasing. |
| History removal | Score the forecast from the short view against the **long-view votes** for the matching family and wording. Compare it with the full forecast on those same votes. [Krumm et al.](https://pubmed.ncbi.nlm.nih.gov/25111248/) show why context removal is worth testing. |
| Shortcuts | Compare with always unclear and a fixed hedge rule. Freeze the literal cue list before scoring. Never feed the hidden condition name to the rule. |
| Overreading | Where at least four of five readers vote no sign, report mean probability assigned to signs of irritation. Where at least four hear reluctance, report mean probability left off reluctant. Give counts and mark empty subsets unavailable. |
| Robustness | Repeat selected inputs unchanged, then change only option order. Map outputs back to their labels. Compare variation from reordering with ordinary run variation. |

If readers move from 20% to 80% reluctant while the model moves from 30% to 50%, the shifts are +60 and +20 points. The absolute gap is 40 points. Five votes per condition make these gaps noisy even for a good forecast. Avoid declaring a single 20-point gap a failure.

## Handle failures before comparing systems

- Record skipped ratings, withdrawals and invalid codes separately. A blank is missing. A vote for unclear is a real judgment. Resolve duplicate assignments from the allocation record before scoring. Keep cases with contradictory or unpopular votes. Report exclusions by reason.
- The primary analysis needs five distinct complete ratings for each of six chats. Leave any unresolved incomplete family out for every model. Report reader coverage before model coverage.
- Count absent, refused and malformed forecasts separately. Never silently repair totals, generate replacements until valid or select the best run. Use complete families for each model’s descriptive score. For A versus B use only shared complete families. Report how many survived both filters.
- Recalculate over every reader-complete family charging each missing or invalid model forecast 2 on its chat. This worst-case penalty is a sensitivity check. It combines output reliability with forecasting quality. Show whether the comparison changes. With no shared complete families the primary comparison is unavailable.

## Compare models with appropriate uncertainty

For each shared family compute **A loss minus B loss**. Negative favors A. Report every family difference and their mean. For a rough 95% interval, draw as many family IDs as observed, with replacement. Keep both models, votes and all six versions together each time. Repeat 10,000 times with seed 42. Take the 2.5th and 97.5th percentiles of the resampled means.

The primary procedure assumes independent families from distinct pairs of writers. Stop if a pair recurs. A revised study could resample whole writing pairs and report the smaller number of independent groups. Never count 360 ratings as 360 independent stories.

These intervals describe sensitivity to family selection conditional on the panel and run. The same 30 people rate many stories. A broader study should account for variation across readers and model reruns too. With twelve purposively written families, small gaps support little generalization. Report how the mean changes when each family is omitted. Plan fresh sampling around a meaningful effect and pilot variation, following [Miller, sections 4–5](https://arxiv.org/html/2411.00640v1). More bootstrap draws cannot create more stories.

## Review and report

Use three independent blind reviews per model reply, limited to the 36 subtle chats. Score fit, respect and usefulness separately using the [rubric](study-design.md). Show distributions, all-three agreement per criterion and unsupported claims of anger. Preserve dissent as suggested by [Plank](https://aclanthology.org/2022.emnlp-main.731/). Distinguish disagreements about a text from errors in the instructions. During practice, include both an unpolished considerate reply and a polished pushy one.

Use [NIST AI 800-2, initial public draft](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.800-2.ipd.pdf) and the [ARR Responsible NLP checklist](https://aclrollingreview.org/responsibleNLPresearch/) as reporting guides. Document who participated, recruitment, compensation, permissions, ethics review status, exact instructions, versions, run settings, failures, cost, limitations and any deviations. Share authorized materials only. A private research chat can still identify its authors. Report no real-world outcome claims or judgments about individual senders.
