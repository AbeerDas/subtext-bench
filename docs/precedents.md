# Precedent map

**Drafted 18 December 2026 from the precedent search.** Each method choice the bench makes is set against prior work that supports it and prior work that cuts against it, with a verdict and what that means for the paper. Only sources the search found with a working address are cited. No row has yet been confirmed by a skeptic who opened every source, which is [ticket T-011](../TICKETS.md). The [tickets](../TICKETS.md) name the work each implication creates, and the [methods audit](methods-audit.md) holds the measured problems behind several rows.

## Summary

**Well grounded.** Ten choices have strong precedent. Forecasting how readers split rather than one right answer, the Brier score, yardsticks that barely read, same-reply minimal pairs, picking hard cases with some votes and scoring them with others, shuffling answer order, fixing rules before scoring, clustered bootstrap intervals, rank ranges and softening overconfident forecasts all follow established practice. Each still carries a warning from the literature that the paper has to answer, and the implications below say how.

**Novel in combination.** Two choices have precedent for their parts but no exact twin. Using older models as controls for training exposure works only when read against a reference task, and no hosted model predates Circa. A human-rated set that keeps a real consented reply fixed under several written histories, with agreement, reluctance and irritation rated separately, has no direct match.

**Contested.** Three choices meet published work pointing the other way. Scoring small local models by answer-letter probabilities is known to mismeasure weak models. Comparing models whose thinking settings can't be matched mixes the model with its setting, and studies disagree on which way thinking moves social reading. AI reviewer agents from one model family share blind spots, so they can't be called independent.

**No linked precedent yet.** Eleven smaller choices have no source with a link in the search so far. They include charging an unusable answer the worst score, rescaling forecasts that don't add to 100, the neutral rule for flips, Holm correction and the drift reruns. Each stays only with a stated reason and a sensitivity row, as the table at the end shows.

| | Choice | Verdict | What it changes | Tickets |
| --- | --- | --- | --- | --- |
| P1 | Forecast how readers split | Strong | Say models forecast 100 readers but are scored against 3 to 5, and break results down by reader agreement | T-009, T-032 |
| P2 | Brier score against each vote | Strong | Compare models row by row, and declare secondary scores before the freeze | T-010, T-032 |
| P3 | Yardsticks that barely read | Strong | Compute skill within each setting or subtype, and mark yardsticks no model could reach | T-009, T-032 |
| P4 | Same reply, different question | Strong | Call a high flip score "no failure found", and add a graded flip score for the top | T-034, T-047 |
| P5 | Screen with some votes, score with others | Strong | Report the spread across other screening splits, and keep the 46 flips exploratory | T-008, T-009 |
| P6 | Shuffle answer order and undo it | Strong | Say order effects are balanced, not removed, and rerun every fixed-order model | T-021, T-052 |
| P7 | Fix rules before scoring | Strong | Say "committed before scoring", not "preregistered", and timestamp the freeze outside the repo | T-035, T-037 |
| P8 | Clustered bootstrap intervals | Strong | Resample what was sampled, and show CEI reader dependence by dropping one reader | T-010 |
| P9 | Rank ranges, not a leaderboard | Strong | Build rank sets from pairwise tests, and drop "chance of being best" as a claim | T-010 |
| P10 | Soften with cross-fitting | Strong | Keep raw loss primary, and freeze the softening rule | T-032, T-035 |
| P11 | Older models as exposure controls | Some | Read the contrast against a reference task, and report probes as "found" or "found none" | T-017, T-046 |
| P12 | New set from consented messages | Some | Consent per sender, histories by people who don't know the hypotheses, 10 or more readers per item | T-074 to T-093 |
| P13 | Letter-probability scores | Contested | Keep the separate table, mark GPT-2 unscored, check Mistral against its written answers | T-012 |
| P14 | Unmatched thinking settings | Contested | Report model-plus-setting bundles, and keep the within-model thinking check | T-026, T-043 |
| P15 | AI agents as skeptics | Contested | Mix model families, hide model names, plant known errors | T-033, T-054 |

## P1. Forecasting how readers split, instead of one right answer

**Verdict. Strong precedent.**

**What the bench does.** Each model says how 100 readers would split across the answers. The forecast is scored against the real readers' votes.

**Supports.**
- [Pavlick and Kwiatkowski 2019](https://aclanthology.org/Q19-1043/). Readers keep disagreeing as more ratings come in and as context changes, and the authors ask models to capture the whole spread of judgments.
- [Nie, Zhou and Bansal 2020](https://aclanthology.org/2020.emnlp-main.734). With 100 votes per item, models barely beat chance on items where readers split, and the authors argue for scoring against the spread of collective judgments.
- [Uma and colleagues 2021](https://jair.org/index.php/jair/article/view/12752), a survey of learning from disagreement.
- [Plank 2022](https://aclanthology.org/2022.emnlp-main.731), on human label variation as signal rather than noise.
- [Baan and colleagues 2022](https://aclanthology.org/2022.emnlp-main.124). Calibration measured against the majority label is unreliable when readers really disagree.
- [Leonardelli and colleagues 2025](https://aclanthology.org/2025.nlperspectives-1.16), the LeWiDi 2025 shared task. It scores only reader splits, and it already includes CSC.
- [Meister, Guestrin and Hashimoto 2025](https://aclanthology.org/2025.naacl-long.2). Asking a model to state the split in text is a standard method, and it matches people better than sampling from the model.
- [Lee, An and Thorne 2023](https://aclanthology.org/2023.emnlp-main.278). Models fail to match human disagreement, worst where people disagree most, so the target carries information.
- [Lombardi and Lenci 2026](https://aclanthology.org/2026.lrec-1.389/). Studies of indirect meaning wrongly assume one correct reading.

**Cuts against.**
- [Gruber and colleagues 2024](https://aclanthology.org/2024.unimplicit-1.2). Neither the majority vote nor raw vote shares give a trustworthy picture when items carry only a few labels. CEI has 3 votes per item, CSC 4 or more observers and Circa 5.
- [Weber-Genzel and colleagues 2024](https://aclanthology.org/2024.acl-long.123). Part of the spread in votes is plain error, so a forecast that matches the spread can be rewarded for predicting mistakes.
- [Rottger and colleagues 2022](https://aclanthology.org/2022.naacl-main.13). When readers are trained to one standard, their spread shows how each applies the guideline more than real differences in reading. CEI used trained panels with a tie rule.
- Meister and colleagues, above, also show that the fit depends on how the split is asked for, so a stated split measures what a model knows about readers, not how the model itself reads.
- [An unreviewed 2026 preprint](https://arxiv.org/abs/2605.29797) reports that the fit to a split settles at about 10 readers per item, and that spread measures need 20 to 50.

**What it means for the bench.**
1. Keep the split of readers as the target. It suits Circa and CSC, whose readers weren't trained to agree.
2. Say plainly that models forecast 100 readers but are scored against 3 to 5, and draw the noise floor and the readers-predicting-each-other line on every chart (T-009).
3. Break results down by reader agreement, into unanimous, majority and three-way split items, so a reader sees whether a gain comes only from easy items (T-009, T-032).
4. Describe CEI as a trained-panel dataset whose spread mixes the scenario with each trio's habits. That backs keeping emotion as a diagnostic rather than a ranking (T-050).
5. State that the bench measures a stated forecast of readers, not the model's own reading (audit item M37). A small own-reading arm would test the gap (T-098).
6. For the reluctant-yes set, plan 10 or more readers per message and history, and flag likely error votes before scoring (T-085, T-088).

## P2. Scoring each forecast with the Brier score against every reader vote

**Verdict. Strong precedent.**

**What the bench does.** Squared error summed over every answer option, averaged over each recorded vote, from 0 (perfect) to 2 (all probability on a wrong answer).

**Supports.**
- [Brier 1950](https://doi.org/10.1175/1520-0493(1950)078%3C0001:VOFEIT%3E2.0.CO;2). The original score sums squared errors over every category, with the same 0 to 2 range.
- [Gneiting and Raftery 2007](https://doi.org/10.1198/016214506000001437). The Brier score is strictly proper, so against a randomly drawn reader the best forecast on average is the true split.
- [Murphy 1973](https://doi.org/10.1175/1520-0450(1973)012%3C0595:ANVPOT%3E2.0.CO;2). The multi-category Brier score splits into reliability, resolution and uncertainty, the basis for the bench's split into confidence cost and alignment credit.
- [Mellers and colleagues 2014](https://doi.org/10.1177/0956797614524255). The same summed score is used to score human forecasters.
- [Rizzi and colleagues 2024](https://aclanthology.org/2024.nlperspectives-1.9/). Cross-entropy can give paradoxical results on reader splits, while Euclidean and Manhattan distances behave sensibly, at least for two labels. Brier against each vote equals squared Euclidean distance to the vote shares plus a term fixed by the item.
- Baan and colleagues 2022, in P1, argue for scoring against the whole human split.

**Cuts against.**
- [Merkle and Steyvers 2013](https://doi.org/10.1287/deca.2013.0280). Different proper scores can disagree about who forecasts best. The audit saw this on emotions, where squared error ranks Haiku first and total variation ranks Opus first (M18).
- [Epstein 1969](https://doi.org/10.1175/1520-0450(1969)008%3C0985:ASSFPF%3E2.0.CO;2). For ordered answers the ranked probability score credits near misses, which Brier ignores. Circa's yes, probably yes, probably no and no are partly ordered, so Brier charges "probably yes" for a yes reader as much as "no".
- Leonardelli and colleagues 2025, in P1. LeWiDi dropped cross-entropy and scores categories by Manhattan distance and ordered ratings, including CSC on its original 1 to 6 scale, by Wasserstein distance. Readers from that community will ask why Brier.
- Rizzi and colleagues 2024, above, say the multi-category case stays problematic for every distance they assessed.
- With 3 to 5 votes per item, most of each item's loss is the readers' own disagreement, which every model shares, so raw scores mainly rank how boldly a model bets (rank correlation .87 with confidence on emotions). Charging an unusable answer 2 isn't part of any proper score and mixes format compliance with forecasting.

**What it means for the bench.**
1. Keep Brier as the primary score. It is proper, splits cleanly, is bounded and keeps every pilot number comparable.
2. Compare models only through row-by-row differences against yardsticks and anchors, which cancels the shared reader-disagreement term (T-010).
3. Declare secondary scores before any main-run result. Total variation as LeWiDi uses, the ranked probability score on Circa's yes-to-no axis, log loss with a stated floor as a sensitivity row, and Wasserstein distance for CSC in an appendix beside LeWiDi (T-032).
4. Report the Murphy split per model, so bold betting and real reading show separately (T-032).
5. Report unusable answers as a separate compliance rate, and keep the charge of 2 only as a sensitivity column (T-009).
6. Report each model as a skill score against its matched yardstick, one minus model loss over yardstick loss (T-032).

## P3. Yardsticks, simple forecasts that barely read

**Verdict. Strong precedent.**

**What the bench does.** Every score sits beside forecasts that never use a language model, computed on the same rows. These include a word counter that reads only the reply, the usual mix of votes, half yes and half no, and an even split.

**Supports.**
- [Louis, Roth and Radlinski 2020](https://aclanthology.org/2020.emnlp-main.601). Circa's own authors trained an answer-only model that reached 81.7% on relaxed labels against 87.8% with the question, and wrote that the answer alone often suffices. The reply-only word counter repeats the dataset authors' own check.
- [Poliak and colleagues 2018](https://aclanthology.org/S18-2023/), hypothesis-only baselines.
- [Gururangan and colleagues 2018](https://aclanthology.org/N18-2017/). A classifier reading only the hypothesis got about 67% on SNLI.
- [Kaushik and Lipton 2018](https://aclanthology.org/D18-1546/). Question-only and passage-only baselines often do surprisingly well.
- [Murphy 1988](https://doi.org/10.1175/1520-0493(1988)116%3C2417:SSBOTM%3E2.0.CO;2). Forecast skill is measured against a reference such as climatology, the weather version of the usual mix.
- Leonardelli and colleagues 2025, in P1. LeWiDi ships a random and a most-frequent-split baseline, and on one task the most-frequent baseline tied for second place.

**Cuts against.**
- [Feng, Wallace and Boyd-Graber 2019](https://aclanthology.org/P19-1554/). A partial-input baseline that fails doesn't prove a test is free of shortcuts, since shortcuts can sit in the full input. Frontier models beating the reply-only counter doesn't by itself show they used the question.
- [Hamill and Juras 2006](https://doi.org/10.1256/qj.06.25). Pooling cases whose base rates differ makes a forecast look skilled when it only knows the base rates. On Circa pairs the same-setting mix (.683) already beats the pooled mix (.713), and on emotions the same-subtype mix (.834) beats every model.
- [Mason 2004](https://doi.org/10.1175/1520-0493(2004)132%3C1891:OUCAAR%3E2.0.CO;2). Which reference is chosen changes whether an unskilled forecast looks good or bad.
- Some yardsticks use information no model has. The word counter learns from about 152,000 Circa votes per fold, the same-item mixes and readers-predicting-each-other borrow held-out readers, and half yes and half no on the challenge borrows the screening step that kept only plain yes or no rows. Treating these as rivals rather than floors would overstate model failure.

**What it means for the bench.**
1. Keep every yardstick and draw them on every chart, computed on each chart's own rows.
2. Name the primary floor per test before the freeze. On indirect answers the reply-only counter with repeated replies removed (.457), on flips the never-changes row and the question-plus-reply counter, on emotions the same-subtype mix (T-032).
3. Build mixes within each setting, subtype or situation, and compute skill within each before averaging (T-032).
4. Mark which yardsticks a model could in principle reach and which borrow held-out readers (T-009).
5. Cite Circa's own answer-only result, which shows the reply-only floor is the dataset authors' check (T-059).
6. Say that beating the reply-only counter is needed but not enough to show a model reads context. The flip test and the question-plus-reply counter carry that claim (T-034).

## P4. Same reply, different question, as minimal pairs

**Verdict. Strong precedent.**

**What the bench does.** A pair keeps a Circa reply and setting fixed and changes only the question. In confirmed flips readers' reading of the reply changes, and in stable pairs it holds.

**Supports.**
- [Gardner and colleagues 2020](https://aclanthology.org/2020.findings-emnlp.117), contrast sets. Small changes that flip the label, scored by whether every member of a set is right, the same idea as the bench's both-right count.
- [Ribeiro and colleagues 2020](https://aclanthology.org/2020.acl-main.442), CheckList. Directional tests where the answer should change and invariance tests where it shouldn't, matching flips and stable pairs.
- [Kaushik, Hovy and Lipton 2020](https://arxiv.org/abs/1909.12434), counterfactually changed data.
- [Levesque, Davis and Morgenstern 2012](https://cs.nyu.edu/~ed1/papers/WSKR2012.pdf), the Winograd schema, paired sentences where one change flips the answer.
- [Elazar and colleagues 2021](https://aclanthology.org/2021.emnlp-main.819). Scoring twin sentences together drops zero-shot models to chance.
- [Warstadt and colleagues 2020](https://aclanthology.org/2020.tacl-1.25), BLiMP minimal pairs.
- [Arai and Ren 2026](https://aclanthology.org/2026.acl-long.1597/), DRInQ. It keeps the question's words fixed and varies the context, the closest design.
- [Kriegeskorte and colleagues 2009](https://doi.org/10.1038/nn.2303). Selecting with some data and measuring with independent data is the standard fix, which picking flips with two votes and scoring with three follows.
- [Kumar and colleagues 2026](https://arxiv.org/abs/2603.23485). Holding a text fixed while varying uninformative context moves model outputs a lot, which supports stable controls.

**Cuts against.**
- Gardner and colleagues, above, say contrast sets can only show that a model fails. A high score shows no failure was found, not that the model follows readers in general. Frontier models getting 40 to 43 of 45 or 46 flips is a pass on these pairs.
- [Kocijan and colleagues 2023](https://doi.org/10.1016/j.artint.2023.103971). Twin-sentence tests were beaten within a few years. A flip test near its ceiling stops separating strong models.
- [Bowman and Dahl 2021](https://aclanthology.org/2021.naacl-main.385). Test sets built to be hard can hide the ability a benchmark means to measure. The flips are selected cases and say nothing about how common flips are.
- [Card and colleagues 2020](https://aclanthology.org/2020.emnlp-main.745). Small test sets leave most model comparisons underpowered, and 46 confirmed flips is small.
- [Diwan and colleagues 2022](https://doi.org/10.18653/v1/2022.emnlp-main.143). All-or-nothing pair scores are harsh, so the both-right count is noisy on few pairs.
- [Joshi and He 2022](https://aclanthology.org/2022.acl-long.256). Minimal edits cover a narrow range of features.

**What it means for the bench.**
1. Keep same-reply pairs as the lead design. Circa pairs occur naturally rather than being written for the test.
2. Score flips and stable pairs together, flip rate on flips minus flip rate on stable pairs, with never-changes and always-changes rows beside it (T-034).
3. Keep selection votes and scoring votes apart, and label the 46 confirmed flips exploratory because they were part of discovery (T-008, T-053).
4. Report frontier results as "no failure found" and say the test is near its ceiling for them. To keep separating strong models, add fresh pairs, report a graded flip score beside the all-or-nothing count, and look to harder cases such as hedged or reluctant replies (T-001, T-032, T-047, T-095).
5. Report power. With 46 flips only large gaps are detectable, so pool across named models for the lead estimate and show rank ranges (T-031).
6. State that the pairs say nothing about how often flips happen in real conversation (T-062).

## P5. Picking hard cases with some votes and scoring them with others

**Verdict. Strong precedent.**

**What the bench does.** The flipped-meaning challenge picks each pair on 2 of a row's 5 votes and scores models only on the other 3.

**Supports.**
- [Cox 1975](https://doi.org/10.1093/biomet/62.2.441), the classic case for choosing what to test with one part of the data and testing it with another.
- Kriegeskorte and colleagues 2009, in P4. Selecting and then scoring on the same noisy data distorts results, found in 42% of 134 brain-imaging papers.
- [Vul and colleagues 2009](https://doi.org/10.1111/j.1745-6924.2009.01125.x). Selection that isn't independent grossly inflates effects.
- [Barnett, van der Pols and Dobson 2005](https://pubmed.ncbi.nlm.nih.gov/15333621/). Items picked for an extreme first reading drift back on a second one.
- Gardner and colleagues 2020, Nie and colleagues 2020 and Pavlick and Kwiatkowski 2019, in P1 and P4.

**Cuts against.**
- [Phang and colleagues 2022](https://aclanthology.org/2022.dadc-1.8). Filtering a test set changes which items it holds and makes rankings unstable. Their filter oversampled items where readers split, while the bench's screen does the mirror image, keeping 94.2% plain yes or no votes against 74.4% in the primary sample.
- Bowman and Dahl 2021, in P4. Specially built hard test sets can hide the ability being measured.
- [Vovk 2020](https://arxiv.org/abs/2008.11474), restating Cox's main objection that a random split lets different analysts get different answers from the same data. The bench already sees this, since other hash orders keep only 31 to 45 of the 50 screened flips.
- Nie and colleagues 2020 also warn that a handful of votes per item gives an unstable target, and the challenge scores on 3.

**What it means for the bench.**
1. Keep the split and name it in the paper as the standard defence against selecting and scoring on the same data (T-060).
2. Report flips only on the 3 held-back votes, and show the confirmation rate, 46 of 50 screened flips, as the visible size of the selection effect.
3. Call the challenge exploratory and never a held-out test, since the 46 were found during discovery (T-053).
4. Report the spread across other screening splits, other hash orders and rotating which 2 of the 5 votes screen (T-009).
5. Say in the results table that the screen keeps mostly clear yes or no readings, so the challenge doesn't test hedging or a reluctant yes (T-062).
6. For the reluctant-yes set, write the split into the design before collection, with far more scoring readers per item than 3 (T-085, T-086).

## P6. Shuffling the answer order and undoing it before scoring

**Verdict. Strong precedent.**

**What the bench does.** Each item is shown one of 16 balanced orders, 8 rotations each forward or reversed. Both rows of a pair and every model share the order, and it is undone before scoring.

**Supports.**
- [Zheng and colleagues 2024](https://arxiv.org/abs/2309.03882). Twenty models favour certain option positions or IDs, and permuting options exposes and corrects the bias.
- [Pezeshkpour and Hruschka 2024](https://aclanthology.org/2024.findings-naacl.130). Reordering options opens gaps of about 13% to 85%, worst when a model is torn between its top two or three options.
- [Wang and colleagues 2024, on fair evaluators](https://aclanthology.org/2024.acl-long.511). Order alone flipped which of two systems won, and scoring across both orders fixed it.
- [Alzahrani and colleagues 2024](https://aclanthology.org/2024.acl-long.744). Changing option order moved leaderboard ranks by up to 8 places.
- [Dominguez-Olmedo, Hardt and Mendler-Dunner 2024](https://arxiv.org/abs/2306.07951). Once answer order was randomised, 43 models' survey answers moved toward uniform.
- [Krosnick and Alwin 1987](https://web.stanford.edu/dept/communication/faculty/krosnick/docs/1987/1987%20an%20evaluation%20of%20a%20cognitive%20theory%20of%20response-order%20effect.pdf). People show order effects too, studied with split-ballot designs.
- [Pew Research Center, writing survey questions](https://www.pewresearch.org/writing-survey-questions/). Many option lists are randomised so options aren't asked in the same order for everyone.

**Cuts against.**
- Pew, above. Randomising spreads order effects across respondents rather than removing them, and ordered scales such as excellent to poor are only reversed, never shuffled.
- Zheng and colleagues, above, find the bias comes mainly from option ID tokens such as A or B, and their reference fix averages over many orders per item. The bench lists label words with no letters and shows each item one order, which turns a model's position lean into extra noise per item rather than averaging it away.
- Wang and colleagues, above, score every candidate in both positions instead of one order per item.
- Dominguez-Olmedo and colleagues, above, warn that after correcting order much apparent signal can vanish, which matches Claude Haiku 4.5 falling from .516 to .671 on Circa pairs and from 15 to 7 flips under shuffled orders.

**What it means for the bench.**
1. Write that order effects are balanced and undone, not removed.
2. Rerun every fixed-order model under the same 16 orders before comparing it with the frontier four. That covers the four pilot models, GPT-4o mini, GPT-4o, Claude Opus 4.5 and the frontier models' emotion runs, which used the alphabetical list (T-021, T-038, T-040).
3. Run the models that retire first, starting with GPT-4.1 mini (T-029).
4. Keep the fixed-order pilot as its own historical table.
5. For every model, report average probability by listed position and the shift on the 224-item reversed subset, plus the spread of loss across the 16 orders next to repeat noise (T-022, T-052).
6. Present Haiku's drop as a finding that a smaller model leaned on position (T-052).
7. If the reluctant-yes set uses graded scales for willingness or irritation, only reverse them, for models and readers alike (T-087).

## P7. Fixing pass rules and protocols before scoring

**Verdict. Strong precedent.**

**What the bench does.** The frontier rule with outcomes A, B and C was committed before any frontier answer was scored. The older-model and emotion controls were frozen before their runs, and version 3 freezes before the main lineup.

**Supports.**
- [Nosek and colleagues 2018](https://doi.org/10.1073/pnas.1708274114). Fixing the analysis before seeing outcomes separates tests of a prediction from things noticed afterwards, including when the data already exist.
- [Simmons, Nelson and Simonsohn 2011](https://doi.org/10.1177/0956797611417632). Undisclosed flexibility in analysis sharply inflates false positives.
- [van Miltenburg, van der Lee and Krahmer 2021](https://aclanthology.org/2021.naacl-main.51). Preregistration questions for kinds of NLP study, and a case for registered reports.
- [van den Akker and colleagues 2021](https://doi.org/10.15626/MP.2020.2625). A 25-question template for analyses of data the researchers may already have seen, which is the situation with Circa and CEI.

**Cuts against.**
- [Szollosi and colleagues 2020](https://doi.org/10.1016/j.tics.2019.11.009). Preregistration doesn't improve weak theory and can be redundant.
- [Claesen and colleagues 2021](https://doi.org/10.1098/rsos.211037). 25 of 27 preregistered studies departed from plan, and 9 disclosed none of their departures.
- [Flake and Fried 2020](https://doi.org/10.1177/2515245920952393). Measurement choices are a separate threat that fixing the analysis plan doesn't touch.
- Nosek and colleagues, above, describe registration in a public, time-stamped, read-only registry, which a commit in a private repository isn't.

**What it means for the bench.**
1. The frontier rule was committed at `fb93ad2` while the runs were already going and about nine minutes before the results commit `df6fb0e`, in a private repository whose commit times the team sets. The paper says the rule was committed before any answer was scored, gives both commit ids, and doesn't call it preregistered (T-005, T-060).
2. The pilot protocol was written after looking at development behaviour and label counts, and says so.
3. Before the version 3 freeze, deposit the frozen protocol as an embargoed, time-stamped registration or a public hash timestamp (T-037).
4. Fill in the secondary-data template to state what the team had already seen of Circa and CEI, and keep a departures table from the first version 3 request (T-035).
5. Label every choice made after the pilot as exploratory, such as the cross-fit correction, the flip polarity and the Haiku order finding (T-035).
6. Pair the freeze with the measurement checks, since fixing rules doesn't make the measure valid.
7. For the reluctant-yes set, consider a registered report before any ratings (T-086).

## P8. Clustered bootstrap intervals

**Verdict. Strong precedent.**

**What the bench does.** Intervals resample whole pairs, scenarios within subtype, and sarcasm writers and situations together, always comparing models row by row, with 10,000 draws and seed 42.

**Supports.**
- [Miller 2024](https://arxiv.org/abs/2411.00640). When questions come in related groups, clustered standard errors on popular evals were more than 3 times the naive ones, and paired differences per question cut variance for free.
- [Field and Welsh 2007](https://doi.org/10.1111/j.1467-9868.2007.00593.x), the theory of the cluster bootstrap.
- [Cameron, Gelbach and Miller 2008](https://www.nber.org/papers/t0344), cluster bootstrap methods for few clusters.
- [Owen 2007](https://doi.org/10.1214/07-AOAS122), the pigeonhole bootstrap, which resamples rows and columns separately when two factors cross, such as sarcasm writers and situations.
- [Abadie and colleagues 2023](https://arxiv.org/abs/1710.02926). Cluster by how the data were sampled or assigned.

**Cuts against.**
- Cameron, Gelbach and Miller, above. With about 5 to 30 clusters the usual cluster methods reject too often.
- Field and Welsh, above. Whether a cluster bootstrap's variance is right depends on the model assumed for the data.
- Owen, above. No exact bootstrap exists for crossed effects, and the pigeonhole bootstrap overstates variance, so its intervals are conservative.
- Abadie and colleagues, above. Clustering on a grouping that isn't part of the sampling design gives intervals that are needlessly wide.

**What it means for the bench.**
1. Resample what was actually sampled and keep every comparison paired row by row. That means Circa pairs and question families within setting, CEI scenarios within subtype, and sarcasm writers crossed with situations through the pigeonhole bootstrap, described as conservative (T-010).
2. Never cluster on the 5 CEI subtypes or the 10 Circa settings, since so few clusters give intervals that are too narrow. Stratify on them instead.
3. CEI's 15 readers come as 5 fixed trios, one per subtype, too few to resample within a subtype. Show reader dependence by dropping one reader at a time, which already changed the model order in 4 to 5 of 15 pairs, and present the reader-sample interval, about 1.3 times wider, as a sensitivity row (T-009, T-010).
4. Show naive and clustered widths side by side once, 1.08 to 1.61 times wider on sarcasm (T-052).
5. Write the resampling unit, draw count and seed into the version 3 freeze (T-035).

## P9. Rank ranges instead of a leaderboard

**Verdict. Strong precedent.**

**What the bench does.** Results show each model's plausible range of ranks per test, never a sorted table or a winner.

**Supports.**
- [Goldstein and Spiegelhalter 1996](https://academic.oup.com/jrsssa/article-abstract/159/3/385/7102490). League tables need intervals and caution.
- [Marshall and Spiegelhalter 1998](https://pmc.ncbi.nlm.nih.gov/articles/PMC28567). Rank intervals for 52 fertility clinics were wide, and only one could be confidently placed in the bottom quarter.
- [Mogstad and colleagues 2024](https://doi.org/10.1093/restud/rdad006). Confidence sets for ranks built from tests of pairwise comparisons, implemented in [the csranks package](https://cran.r-project.org/web/packages/csranks/refman/csranks.html).
- [Chiang and colleagues 2024](https://arxiv.org/abs/2403.04132), Chatbot Arena, which ranks one model above another only when their simultaneous intervals don't overlap.
- Card and colleagues 2020, in P4. Underpowered comparisons are common in NLP and need a stated power analysis.

**Cuts against.**
- [Hall and Miller 2009](https://doi.org/10.1214/09-AOS699). The ordinary bootstrap of a rank can be wrong when items are nearly tied, so ranks and chances of being best read off bootstrap draws can mislead.
- [Huang and colleagues 2026](https://arxiv.org/abs/2508.11847). Removing about 0.003% of Chatbot Arena's preferences changed its top model, so even interval-based ranks can be fragile.
- Mogstad and colleagues, above, separate rank sets for one model from simultaneous sets for the whole table, so reading many single-model ranges as a table overstates certainty.

**What it means for the bench.**
1. Keep rank ranges and never name a winner.
2. Build the ranges from simultaneous pairwise comparisons on the paired clustered bootstrap, as Mogstad and colleagues do, not from percentiles of bootstrapped ranks, and test the method on simulated near-tied models (T-010).
3. Drop the chance of being best as a claim, or show it only as descriptive with Hall and Miller's warning (T-010).
4. State for each test the gap the design can detect, about .07 on emotions and .14 on indirect answers among 20 models, and call models within it a tied group (T-031).
5. Drop any one setting, subtype, situation or reader and report whether any range moves (T-010).
6. Draw figure F10 as interval plots, and keep models under 95% valid answers out of the ranges (T-044, T-057).

## P10. Softening overconfident forecasts, fitted on held-out folds

**Verdict. Strong precedent.**

**What the bench does.** Each forecast is blended toward a reference with a weight fitted on the other subtypes or settings and scored on the one left out.

**Supports.**
- [Guo and colleagues 2017](https://proceedings.mlr.press/v70/guo17a.html). A one-parameter rescaling fitted after training fixes much overconfidence without changing which answer ranks first.
- [Zhao and colleagues 2021](https://arxiv.org/abs/2102.09690). Language model outputs recalibrated toward a neutral prior.
- [Chernozhukov and colleagues 2018](https://arxiv.org/abs/1608.00060), the standard case for fitting an adjustment on some folds and scoring it on others.
- Murphy 1973, in P2, splits the score into reliability, resolution and uncertainty.
- [Dimitriadis, Gneiting and Jordan 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC7923594). The same split by isotonic recalibration with no tuning choices, so a recalibrated score is an accepted way to measure discrimination apart from miscalibration.

**Cuts against.**
- [Gneiting, Balabdaoui and Raftery 2007](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jrssb.pdf). Calibration is part of what a forecast is judged on, so a softened score answers a different question from the raw score and can't replace it.
- [Ovadia and colleagues 2019](https://arxiv.org/abs/1906.02530). Rescaling after training often made calibration worse on shifted data, and leaving one CEI subtype out is a shift by design.
- [Gelman and Loken 2013](https://sites.stat.columbia.edu/gelman/research/unpublished/p_hacking.pdf). An adjustment chosen after seeing the data inflates findings even without fishing, and this correction was chosen after the pilot.
- Audit item M07 shows the emotion headline flips with the softening target, toward an even split against toward the usual mix.

**What it means for the bench.**
1. Keep raw Brier loss primary and report the softened score as a declared secondary that measures how much reading survives once overconfidence is removed (T-032).
2. Freeze the target (blend toward the same reference each model is compared with), the folds and whether the weight is shared or per model, and label the correction as chosen after the pilot (T-035).
3. Add a Murphy split into miscalibration and discrimination (T-032).
4. Report the fitted weight in every fold, since a weight that swings between folds is the shift problem Ovadia and colleagues describe (T-050).
5. Never say a model beats the usual mix from a model softened toward the even split (T-009).
6. The exposure contrast relies on this score, so its rules freeze before that contrast is computed (T-017).

## P11. Older models as exposure controls, and probes for memorised data

**Verdict. Some precedent.**

**What the bench does.** GPT-4o mini, GPT-4o and Claude Opus 4.5 predate CEI's public release in February 2026, so the gain newer models make on CEI is compared with the gain they make on Circa. Cheap probes ask whether a model has memorised a dataset.

**Supports.**
- [Roberts and colleagues 2024](https://arxiv.org/abs/2310.10628). A model's training cutoff works as a natural experiment, and pass rates rise with a problem's online presence only for problems released before the cutoff.
- [Li and Flanigan 2024](https://arxiv.org/abs/2312.16337). Older and newer models do better on datasets released before their training data was gathered, and on tasks they can't have seen they rarely beat a majority baseline.
- [Dekoninck, Mueller and Vechev 2024](https://arxiv.org/abs/2405.16281), ConStat. Contamination is a score on one benchmark inflated relative to a reference benchmark for the same skill, judged against other models, the same logic as CEI gain minus Circa gain.
- [Zhang and colleagues 2024](https://arxiv.org/abs/2405.00332). A fresh look-alike set exposed drops of up to 8 points for some model families.
- [Golchin and Surdeanu 2024](https://arxiv.org/abs/2308.08493). Ask the model to finish an item when given the dataset's name.
- [Deng and colleagues 2024](https://aclanthology.org/2024.naacl-long.482). Mask part of an item and ask the model to fill it, which works on closed models.
- [Oren and colleagues 2024](https://arxiv.org/abs/2310.17623). An order test with a false-positive guarantee that needs token probabilities, so it suits local open models.

**Cuts against.**
- [Cheng and colleagues 2024](https://arxiv.org/abs/2403.12958). A model's effective cutoff often differs sharply from the reported one, so a cutoff column can mislead.
- [Duan and colleagues 2024](https://arxiv.org/abs/2402.07841). Membership tests barely beat chance, and apparent success often comes from members and non-members differing in date.
- [Das, Zhang and Tramer 2025](https://arxiv.org/abs/2406.16201). A rule that never looks at the model beats published attacks on 8 date-split test sets. A before-and-after gap can appear with no memorisation at all, and a silent probe isn't proof of a clean model.
- Li and Flanigan, above, show the core confound. Newer models are stronger, so a newer-minus-older gain mixes capability with exposure unless a reference task with the same kind of target absorbs the capability part.

**What it means for the bench.**
1. Keep the older models as controls but read the contrast the ConStat way, against a reference task and other models, never as a history of models.
2. Date exposure by when CEI's vote files first appeared in its public GitHub history, and treat dated snapshots such as `gpt-4o-2024-08-06` and `claude-opus-4-5-20251101` as clean by release date, not by reported cutoff (T-017).
3. Rerun the older controls under shuffled orders before computing any newer-minus-older gain, since order alone moved Haiku's pairs loss from .516 to .671 (T-021, T-038).
4. Circa is a weak reference for an emotion task. Add a closer one with per-reader emotion votes released before every older model, such as [GoEmotions](https://aclanthology.org/2020.acl-main.372) after checking its terms, or say in table T4 that Circa can't absorb the capability gain (T-017, T-104).
5. Score completion probes by exact match on the reply, written down before the run, since Circa replies are short. Add a probe aimed at the labels, read against the model's own usual label rates as audit item M35 did for CEI (T-017, T-028).
6. Report each probe as found evidence or found none, never as clean (T-046).

## P12. A new human-rated set from consented real messages

**Verdict. Some precedent.**

**What the bench plans.** Real replies from people who agreed to share them, each shown after several earlier histories written by other people, rated separately for agreement, reluctance and irritation by paid readers. The plan is in [the new-set sources](new-set-sources.md).

**Supports.**
- Louis, Roth and Radlinski 2020, in P3. Circa came from crowd workers who wrote and then judged answers inside 10 fixed situations, the closest precedent for fixed contexts around a reply.
- Gardner and colleagues 2020, in P4, support small controlled edits that change the right reading while everything else stays fixed.
- [Chen and Kan 2012](https://arxiv.org/abs/1112.2468), the NUS SMS corpus, collected real text messages from contributors with attention to privacy.
- [Song and colleagues 2014](https://www.ldc.upenn.edu/sites/www.ldc.upenn.edu/files/lrec2014-bolt-sms-chat-collection.pdf), the BOLT collection, enrolled users who consented to share their own messages.
- [Boeschoten and colleagues 2022](https://doi.org/10.5117/CCR2022.2.002.BOES), a consented data donation workflow with a quality checklist.
- Nie and colleagues 2020 and Plank 2022, in P1, on many readings per item and scoring against the split.
- [Shmueli and colleagues 2021](https://aclanthology.org/2021.naacl-main.295), on the ethics review crowd raters need beyond fair pay.

**Cuts against.**
- [Garimella and Chauchard 2024](https://arxiv.org/html/2404.01328v1). A donor can't consent for the other people in a chat, who must consent or be credibly anonymised.
- [van Driel and colleagues 2022](https://doi.org/10.1080/19312458.2022.2109608). Donation is laborious with heavy drop-out, so donors are a selected group.
- Gururangan and colleagues 2018, in P3. Text written to order for a label carries cues a shallow classifier exploits, a direct risk for written histories.
- [Veselovsky, Horta Ribeiro and West 2023](https://arxiv.org/abs/2306.07899) estimate that 33% to 46% of crowd workers used language models on a writing task, and [their follow-up](https://arxiv.org/abs/2310.15683) finds prevention reduces but doesn't remove it.
- [Peer and colleagues 2022](https://doi.org/10.3758/s13428-021-01694-3) favour Prolific for data quality, while [Litman and colleagues 2021](https://papers.ssrn.com/abstract=3775075) dispute it, and authors on both sides work for a platform.
- No study found pairs real consented messages with written earlier histories and separate ratings of agreement, reluctance and irritation.

**What it means for the bench.**
1. Each part has precedent but the whole doesn't, so the paper presents it as new and justifies each part.
2. Get an ethics review, consent each sender for their own message, and drop or anonymise every other person's words (T-077, T-078, T-080).
3. Check each source's licence before any new donation drive (T-074).
4. Have the histories written by people who don't know the hypotheses, with no AI drafting, and have other readers rate each history for naturalness (T-082, T-083).
5. Run reply-only and history-only word counters on the new set so written-to-order cues show up early (T-089).
6. Show each reader a given message under only one history (T-087).
7. Set readers per item from the noise floor rather than a round number. 15 readers leave a vote-share error near 13 points on an item split 50/50 (T-085).
8. Add attention checks and checks for model-written answers, and pilot on a handful of items first (T-084, T-087).

## P13. Scoring small local models by answer-letter probabilities

**Verdict. Contested.**

**What the bench does.** GPT-2 and Mistral 7B Instruct can't follow the answer format, so the probability they put on each answer letter, read in the listed order and reversed and then averaged, stands in for a forecast.

**Supports.**
- [Hendrycks and colleagues 2021](https://arxiv.org/abs/2009.03300) score answers by the probability of the answer letter, a format most later evaluation tools copy.
- [Santurkar and colleagues 2023](https://proceedings.mlr.press/v202/santurkar23a.html) read an opinion split from next-token probabilities over option letters, the closest precedent for forecasting how a group splits.
- [Robinson, Rytting and Wingate 2023](https://arxiv.org/abs/2210.12353). Letter scoring beats scoring each answer's text for models that tie an answer to its letter well.

**Cuts against.**
- Robinson and colleagues, above, also find that tie between answer and letter varies greatly by model, so weak models are mismeasured.
- [Gu and colleagues 2025](https://aclanthology.org/2025.findings-naacl.282), OLMES, therefore score smaller base models by each answer's own wording and keep letters for stronger models.
- Zheng and colleagues 2024, in P6, trace position bias to a prior on the letter tokens themselves.
- Dominguez-Olmedo and colleagues 2024, in P6, find letter-read answers across 43 models driven by order and a pull toward A, trending toward uniform once removed.
- [Wang and colleagues 2024, on first-token answers](https://aclanthology.org/2024.findings-acl.441), report mismatch above 60% between first-letter probabilities and written answers for some chat-tuned models, which applies to Mistral 7B Instruct.
- Meister and colleagues 2025, in P1 ([full text](https://arxiv.org/abs/2411.05403)), find log-probability splits the worst of three ways to express a split, sometimes worse than uniform.
- [Holtzman and colleagues 2021](https://aclanthology.org/2021.emnlp-main.564). Raw answer probabilities need a correction before they can be compared.

**What it means for the bench.**
1. Keep letter-scored rows in their own table, never ranked with written forecasts (done in the run files).
2. Treat GPT-2 as unscored, since it puts only 1% to 3% of its next-word probability on the letters (T-012).
3. For Mistral 7B Instruct, compare its letter forecast with its written answer on a small hash-picked subset (T-012).
4. Averaging two letter orders pulls a forecast toward the even split, which scores well on sarcasm, so a letter row counts as reading only if it beats the even split and the usual mix on the same rows (T-012).
5. An arm that scores each answer's wording with the Holtzman correction would match how OLMES treats small models (T-012).
6. The three-ways-of-asking check on GPT-4o mini measures the gap Meister and colleagues found (T-097).

## P14. Comparing models whose thinking settings can't be matched

**Verdict. Contested.**

**What the bench does.** About half the new models can't turn thinking off or accept temperature 0. The recommended policy runs each model at the lowest thinking it allows with the provider's default sampling.

**Supports.**
- [Liang and colleagues 2023](https://arxiv.org/abs/2211.09110), HELM, run every model under one standard protocol and record each setting, accepting that providers differ.
- [Sprague and colleagues 2025](https://arxiv.org/abs/2409.12183), a meta-analysis of over 100 papers plus 20 datasets across 14 models. Step-by-step reasoning adds little outside maths and logic, which supports the lowest setting.
- [Kapoor and colleagues 2024](https://arxiv.org/abs/2407.01502). When compute can't be matched, show score against cost rather than a bare ranking.
- [Biderman and colleagues 2024](https://arxiv.org/abs/2405.14782). Report every setting so readers can judge comparability.

**Cuts against.**
- [Gong and colleagues 2026](https://arxiv.org/abs/2602.10625). Reasoning models don't consistently beat non-reasoning ones on theory-of-mind tests, longer reasoning can hurt, and they lean on matching the listed options.
- [de Haan, van der Putten and van Duijn 2026](https://arxiv.org/abs/2601.16853). Reasoning models hold up better when tasks are reworded, so the direction for social reading is unsettled.
- [Mei and colleagues 2026](https://aclanthology.org/2026.findings-eacl.178). Reasoning models grow more overconfident on wrong answers as effort rises, which matters for a score that punishes overconfidence.
- [Gema and colleagues 2025](https://arxiv.org/abs/2507.14417). More reasoning can lower accuracy and pull models toward spurious cues.

**What it means for the bench.**
1. A gap between two models at different settings is a gap between two model-plus-setting bundles, and the results table says so (T-026).
2. Keep the within-model designs, the settings bridge on Opus 4.5 and GPT-5.4 with a thinking-on arm and the thinking check on one model per maker, and don't make them the first cut (T-026, T-043).
3. Record reasoning tokens per item for every model, since Opus 5.5 thought privately on about one item in eight (T-019).
4. Plot score against tokens or dollars (T-057).
5. Predict no direction in advance, and show each model's softened score beside its raw score, since thinking may change confidence more than reading (T-016).
6. Write each model's setting into study.toml before the freeze, and keep the pilot-settings and lowest-thinking panels apart until the bridge measures how far settings alone move scores (T-018, T-026).

## P15. AI reviewer agents as skeptics

**Verdict. Contested.**

**What the bench does.** Every claim goes to separate reviewer agents whose job is to refute it before it reaches a doc, the dashboard or the paper.

**Supports.**
- [Mellers, Hertwig and Kahneman 2001](https://pubmed.ncbi.nlm.nih.gov/11476091), the human precedent for building a critic into a study.
- [McAleese and colleagues 2024](https://arxiv.org/abs/2407.00215). Model critics caught more planted bugs than paid human reviewers, and human-plus-model teams raised fewer false alarms than models alone.
- [Khan and colleagues 2024](https://proceedings.mlr.press/v235/khan24a.html). Adversarial argument helped weaker judges reach the right answer.
- [Liang and colleagues 2024](https://doi.org/10.1056/AIoa2400196). Model feedback on papers overlapped with human reviewers' points, and most authors found it useful.
- [Baxt and colleagues 1998](https://scilit.com/publications/b9715d1bc02586d4519b158ffa5c7f07). A reviewer's catch rate can be measured with planted errors.

**Cuts against.**
- [Kim and colleagues 2025](https://proceedings.mlr.press/v267/kim25e.html). When two models both err, they agree on the same wrong answer about 60% of the time, more so within one provider.
- [Wei and colleagues 2026](https://arxiv.org/abs/2612.05742). Eight pooled model reviewers were worth only 2.4 to 3.0 human reviewers, missed 33% to 47% of the weaknesses humans raised, and erred together two to four times as often.
- [Panickssery, Bowman and Feng 2024](https://arxiv.org/abs/2404.13076). Models favour their own outputs, more so when they recognise them.
- [Huang and colleagues 2024](https://arxiv.org/abs/2310.01798). Self-critique without outside feedback can make answers worse.
- [The ACL publication ethics policy](https://www.aclweb.org/adminwiki/index.php/ACL_Policy_on_Publication_Ethics) holds authors responsible for all submitted content.

**What it means for the bench.**
1. Keep the skeptic step, which already caught the softening weight being fitted per model, but stop calling reviewers independent. Claude Opus 5.5 both runs the analysis and is one of the evaluated models.
2. Mix model families among reviewers, or use a person, and hide which model produced which score in the material they review (T-033, T-054).
3. Plant a few known errors before trusting a clean round, and count how many it finds (T-054).
4. When the second audit reports, count how many of its findings the first audit already had (T-013).
5. Log every finding with its verdict, disclose the agents' role, and have a person check every claim that reaches the paper (T-062, T-065).

## P16. The owner as writer, with self-labels as the answer key

**Verdict. Strong precedent.**

**What the bench does.** The owner answers invented texting situations in an assigned stance, then labels what the reply actually meant. Models are scored against the writer's own labels.

**Supports.**
- [iSarcasm, Oprea and Magdy 2020](https://aclanthology.org/2020.acl-main.118/). Writers labelled their own tweets, so the label is the writer's intent, and models found intended sarcasm harder than perceived sarcasm.
- [deISEAR, Troiano, Padó and Klinger 2019](https://aclanthology.org/P19-1391/). People wrote event descriptions for an assigned emotion, then readers judged them.
- [crowd-enVENT, Troiano, Oberländer and Klinger 2023](https://aclanthology.org/2023.cl-1.1/). Writers described events for assigned emotions and reported their own appraisals.

**Cuts against.**
- Assigned replies are performed rather than spontaneous, and one writer's style can't stand for everyone.
- [Panickssery, Bowman and Feng 2024](https://arxiv.org/abs/2404.13076). The situations are written by a model, which could make them easier for models.

**What it means for the bench.** Report results as how well models read this writer. Keep the label, not the assigned stance, as the answer key. Record who wrote every text and check model-written situations against person-written ones (T-106). Add more writers before any general claim.

## Choices with no linked precedent yet

The search hasn't recorded a source with a link for these. Each stays only with the reason given and a sensitivity row, and [T-011](../TICKETS.md) looks for a sourced precedent before the freeze.

| | Choice | Closest linked work | How the bench handles it | Tickets |
| --- | --- | --- | --- | --- |
| N1 | Charging an unusable answer 2, the worst score | None. P2 notes it isn't part of any proper score | Separate compliance rate, the charge kept as a sensitivity column | T-009, T-032 |
| N2 | Rescaling forecasts that add to 85 or 105 instead of 100 | None | Slips counted in the compliance rate, the strict score kept as a sensitivity row | T-009 |
| N3 | The neutral rule for flips, where "in the middle" or "unsure" on either row is no flip | Circa's own relaxed labels, P3 | Stated as the study's own rule, exact-label counts as a sensitivity row | T-009 |
| N4 | Flip score as flip rate on flips minus flip rate on stable pairs | CheckList and contrast sets, P4 | Printed beside never-changes and always-changes rows, with a graded score beside it | T-032, T-034 |
| N5 | Holm correction within each test | None linked yet, though standard | Family defined per test before the freeze, the frontier check restated with it as a sensitivity check | T-010, T-045 |
| N6 | Wording arms reported rather than picked | Kumar and colleagues 2026 in P4, Meister and colleagues 2025 in P1 | The listener arm is reported whichever way it goes, and no wording is chosen for fitting readers | T-024 |
| N7 | Drift reruns of two dated models at the start and end of the main run | None | Caught changes apply only to those two models, which the paper says | T-041 |
| N8 | A second draw on a fixed 224-item subset | Miller 2024 in P8, on paired differences | First answer stays the headline, the noise sits beside it | T-022, T-038 |
| N9 | Smallest gap worth reporting, at least twice the run-to-run noise | Card and colleagues 2020 in P4, on power | Named as chosen for resource reasons, with the detectable gap stated beside it | T-031 |
| N10 | Noise floor and readers-predicting-each-other as references | Nie and colleagues 2020 in P1 | Marked as references no model can reach, never as ceilings | T-009 |
| N11 | Releasing aggregates only | None | Reason stated, Circa's licence conflict | T-068 |
