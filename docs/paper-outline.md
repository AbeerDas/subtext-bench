# Paper outline

**Outline as of 18 December 2026, after the [methods audit](methods-audit.md).** The [roadmap to the paper](roadmap-to-paper.md) gives the runs behind each section. Every claim here is framed against free references, because a word counter that sees only the reply already beats three of the four pilot models on indirect answers.

## Working title

**Do Language Models Follow the Readers? Forecasting How People Read Indirect Answers, Emotion and Sarcasm**

Two alternatives.
- *Do Language Models Change Their Reading When Readers Do?*
- *When Readers Flip. Testing Whether Language Models Change Their Reading of a Reply When People Do*

The title leaves out "subtext" because Ahuja, Li and Lampinen (2026) already use it, for producing subtext rather than reading it. The benchmark keeps its name in the body, with one sentence on the difference.

**The one-sentence main finding** is written from run files after the main run. Two drafts are held ready, one for each way the lead result can come out.

## Research questions

- **RQ1, the lead.** The same reply can read as yes under one question and no under another. When readers' reading flips that way, does a model's flip too? And when readers hold steady, does the model hold steady?
  - It is measured on the confirmed flips with matched stable pairs, 46 from the pilot challenge plus whatever growth the owner picks.
  - Every result sits beside a forecast that never changes and a word counter that reads the question and reply.
  - The primary estimate is pooled across models. The existing 46 were part of discovery, so results on them are exploratory.
- **RQ2.** Beyond the question, does seeing the setting improve forecasts of how full-context readers split? This is Circa full context minus question plus reply, under the version 2.1 wording that says what a reduced view hides. The gain is reported raw, against a recalibrated reply-only forecast and against the usual mix.
- **RQ3.** Are the reader splits models state for emotion (CEI) and sarcasm (CSC) calibrated, and do they carry signal beyond forecasts that never read the text? Emotion is a diagnostic of how models lean, not a ranking.
- **RQ4, exploratory.** How much do answer order, the emotion question's perspective wording, call settings, thinking effort, run-to-run noise and possible training exposure move the answers above?

## Claimed contributions

Each holds whichever way version 3 comes out.

1. **A flipped-meaning test built from real human-written exchanges.**
   - A flip counts only when votes that played no part in choosing the pair confirm it.
   - Each flip comes with a matched stable pair. The score rewards changing only when readers change, so a model that never changes and one that always changes both score 0.
   - DRInQ, PaCE, ImplicatureX and Lombardi and Lenci are the closest work. None scores against held-out reader votes with stable controls.
2. **Free references on every test, and what they show.**
   - Even split, usual mix, per-setting, per-subtype and per-situation mixes, a word counter, the human leave-one-reader-out score and the noise floor.
   - On indirect answers a word counter reading only the reply beats three of four pilot models. On emotions a label mix that never reads the scenario beats every model, while each model still adds a small real signal beyond it.
   - A split of the score into calibration and scenario signal, tested against a shuffle reported scale-free.
3. **A December 2026 evaluation of 18 current models plus older controls**, under one frozen protocol with balanced answer order and per-model settings, reported as rank ranges with the detectable gap stated for each test.
4. **Measurement findings that move scores, each with its size.** Answer order and end-of-list pull, perspective wording, call settings measured by a bridge with a thinking-on arm, arithmetic slips and abstentions, reduced-view wording that made one model decline, hedge labels in exact-label counts, and letter-probability scoring of local models.
5. **A release of aggregates only.** Results, runner code, frozen protocols and a local dashboard. No per-item data, in keeping with Circa's unresolved license.

## Not claimed

- **Anything about willingness, reluctance or irritation in a reluctant yes.** No public data labels them, so "oh i can do it i guess" is motivation only.
- **A ranking of models on emotion.** The emotion test reports leans and signal beyond the label mix.
- **A fine ranking of the lineup.** With 15 to 20 models only gaps of about .137 on indirect answers, .069 on emotions, .105 on sarcasm and .162 on the challenge are detectable. Smaller gaps are described, not ranked.
- **That models reach or fall short of human performance.** The human leave-one-reader-out score and the noise floor are references, not ceilings a model could reach.
- **That the setting helps.** In the pilot no model clearly gained from it, and DeepSeek narrowly lost.
- **That the older models trace a history of language models.** They are controls, and no hosted model predates Circa.
- **A general emotional-intelligence score**, or how common reader flips are in natural text.

## Sections

1. **Abstract.**
   - It says this is a secondary analysis of public data.
   - It gives the lead comparison against its references, the number of confirmed flips and the model versions.
   - It gives the pooled discrimination with its interval and valid coverage, and one limit, the small emotion and sarcasm panels.
2. **Introduction.**
   - One clearly fictional exchange, such as "I have to work late" under "Coming to dinner?" and under "Busy tonight?".
   - What result would count against the hypothesis. That would be a model that changes whenever any context appears, or one that does no better than the word counter.
   - The four questions, the contributions and the main finding.
3. **Related work.**
   - **Forecasting disagreement.** LeWiDi 2025 (which already used CSC), DeMeVa, Opt-ICL, Lee 2023, Baan 2022, Meister 2025, Ni 2026, Inoshita 2026, Calibrate Don't Retrain.
   - **Implicature and pragmatics with LLMs.** Circa, PUB, Ruis 2023, Hu 2023, DRInQ, PaCE, ImplicatureX, Lombardi and Lenci, and the pragmatics survey.
   - **Minimal pairs and invariance.** Gardner 2020 contrast sets, CheckList, Failure of Contextual Invariance.
   - **Option-order bias.** Zheng 2024, Pezeshkpour and Hruschka, Dominguez-Olmedo 2024, Wang 2024.
   - **Emotional intelligence and theory of mind.** EQ-Bench 4, EIBench, SimpleToM, TactfulToM.
   - **The name overlap** with Beneath the Surface.
   - Methods are compared by what stays fixed, who judged, and how disagreement enters the score.
4. **Data and design.**
   - **Three sources.** Circa (2020), CEI (public February 2026, CC BY 4.0 data, MIT code) and CSC (2024, MIT), with versions and hashes. Circa's license conflict is stated.
   - **From source to scored items.** Rows are traced through exclusions, with fresh items kept apart from reused ones. CEI is reused, and each of its subtypes was rated by one fixed trio of readers.
   - **Who saw what.** What readers saw, what models saw, and what stayed hidden. Circa readers always saw the full exchange.
   - **The flipped-meaning set.** Two votes pick each pair and three others score it. It records that the pairs come from one greedy hash order, how much other orders change them, and the yes-side, no-side and neutral definition of a flip.
   - **Release.** Only aggregates, and every example is fictional.
5. **Systems and analysis.**
   - **Models and settings.** The lineup with requested and resolved ids, per-model settings from study.toml, measured reasoning tokens, API versions, costs, and the bridge that measures what settings alone do.
   - **Prompt and scoring.** The prompt, the 16 balanced answer orders and the parser, plus one worked score. Arithmetic slips are rescaled and counted in a compliance rate, ties split credit, and the strict score is a sensitivity row.
   - **References.** The full list from contribution 2, each computed on the same rows as the models it sits beside, and each model softened toward the same reference it is compared with.
   - **Statistics.** What gets resampled together (question families, scenarios within subtype with readers treated as a sample, writers and situations clustered both ways for sarcasm). Each model is tested against two references and one anchor with Holm correction, and results show rank ranges and the chance of being best. The minimum meaningful difference per test, the invalid-answer rule, the cross-fit correction labelled as chosen after the pilot, and the frozen commit hashes.
6. **Results.**
   - 6.1 Coverage, compliance (slips, abstentions, refusals), cut-off replies and cost.
   - 6.2 Following the readers (RQ1), against the never-changes and word-counter rows.
   - 6.3 The setting effect (RQ2), in its three versions.
   - 6.4 Emotion and sarcasm calibration and signal (RQ3), with emotion as a diagnostic.
   - 6.5 Robustness (RQ4), covering order, perspective, settings, thinking, repeats, drift and exposure.
7. **Discussion.**
   - For each finding, the strongest competing explanation and the result that separates it. Examples are order bias against reading, perspective mismatch against reading, label habits against reading, and exposure against skill.
   - A short divergent-validity note. EQ-Bench 4 ranks don't predict emotion-forecasting order, included only after the numbers are checked on eqbench.com.
8. **Limitations.** Required by ACL Rolling Review.
9. **Ethics, reproducibility and AI assistance.**
   - Credit and permitted use per dataset, and which providers received public research text.
   - Costs, commands, commits and input fingerprints.
   - AI assistance. Claude agents designed, ran and analysed the study, Claude Opus 5.5 is among the evaluated models, and a human author reviewed every claim.

**Appendices.**
- The original version 2 pilot (temperature 0, fixed order) as a separate historical panel.
- The older hosted controls on the pilot's exact settings.
- Letter-scored local models, GPT-2 and Mistral 7B Instruct, in their own table with letter share, order shift, mean top probability and the even-split row.
- Subtype tables, descriptive only, since each subtype had its own three readers.
- CSC placed against LeWiDi 2025, in words until the metrics match, since LeWiDi scores Wasserstein distance on 1 to 6 ratings.
- Every comparison with its interval, and per-model tables and costs.
- The prompt template, with fictional content only.

## Figures

- **F1. The design.** One fictional reply under two questions. Readers flip in one pair and hold in the other. It shows the two screening votes and three scoring votes, and how the stable pair is matched.
- **F2, the headline. Following readers.** One point per model. Flip rate on confirmed flips runs along the bottom, and flip rate on stable pairs runs up the side, each with an interval. The never-changes forecast sits at the corner and the word counter is marked. A model that changes at random sits on the diagonal. The ideal is far right and low.
- **F3. Setting effect.** A forest plot of full context minus question plus reply per model, raw and against a recalibrated reply-only forecast, with a zero line.
- **F4. Emotion calibration ladder.** Per model, raw loss, then softened toward each reference. Reference lines mark the even split (.875), the three label mixes (.869 for the other four subtypes, .854 leaving one scenario out and .834 within the subtype), the noise floor (.676) and the human leave-one-reader-out score (.810, labelled not a ceiling).
- **F5. Score split.** Concentration cost against alignment credit, one point per model, with alignment set against its within-subtype shuffle.
- **F6. Reliability diagram.** The probability each model gave its favourite answer against the share of readers who picked it.
- **F7. Answer order.** Each model's average probability by listed position under the balanced orders, against an even share, and the loss change on the reversed subset.
- **F8. Settings and thinking.** The settings bridge's three arms, and the paired change from lowest to higher thinking for the three models in the thinking check.
- **F9. Emotion leans.** Each model's signed lean toward anger and toward joy plus trust, with readers' shares and the label mix as references.
- **F10. Rank ranges.** Each model's plausible range of ranks per test, in place of a sorted table.

## Tables

- **T1. Datasets.** Rows, votes per item, reader agreement, label count, noise floor, human leave-one-reader-out score, license, public date.
- **T2. Models.** Maker, requested and resolved id, route, settings, median and 90th-percentile reasoning tokens, cut-off replies, valid share, cost, documented knowledge cutoff.
- **T3. Main results.** Reference rows on top, then each model with its interval and rank range. Every caption names its row set.
- **T4. Possible training exposure.** Cutoff against each dataset's public date, the free lean check, probe rates against pre-release models' chance rates, and the older-against-newer contrast.
- **T5. Robustness.** Listener and guidance wording, order, named keys, settings bridge, repeat noise and drift, each as a paired change with an interval.
- **T6, appendix.** The pilot results reproduced.

## Threats to validity

- **Construct.**
  - Circa readers always saw the full exchange, so reduced views measure forecasting full-context readers from less information, not how readers shift.
  - CEI's instructions say speaker while its sample screen says listener, and readers were told surprise includes confusion while models were not.
  - CEI readers have strong personal label habits, and each subtype's label mix mixes scenario kind with its trio's habits.
  - Models forecast 100 readers but are scored against 3 to 5 readers per item.
  - Sarcasm scores treat observers as the truth, and writers sometimes disagree with them.
  - No public labels exist for reluctance.
- **Measurement.**
  - Reversing the answer list raised every pilot model's loss by .04 to .12 on 10 items. The balanced orders address it.
  - Raw emotion loss mostly ranks how boldly a model bets, and the emotion ranking changes with the metric.
  - Arithmetic slips, abstentions and cut-off replies can decide close results without the grading fixes.
  - Single runs carry sampling noise once temperature can't be set, which the second draw measures.
  - Letter-probability scores reward flatness and letter position.
- **Selection.**
  - The challenge's pairs come from one hash order, and other orders keep 31 to 45 of its 50 shift pairs.
  - The challenge holds clear yes or no readings only, and the primary Circa sample is short repeated replies.
  - The cross-fit correction and the flip polarity were chosen after the pilot. Both are frozen before version 3.
- **Statistics.**
  - About 300 emotion scenarios at 60 per subtype, and 46 confirmed flips before any growth.
  - About half the item-to-item noise in emotion gaps comes from which emotions the three readers picked. Treating readers as a sample widens intervals about 1.3 times.
  - Sarcasm's 256 replies share 45 situations.
  - Many models raise the risk of chance findings, which the Holm correction and rank ranges address.
- **Comparability.**
  - Several new models can't turn thinking off or accept temperature 0, and the bridge measures how much that matters.
  - Providers drift, aliases such as gemma4:31b can move, hosts differ, and API versions change behaviour. Saved records can't show a silent model change for Claude.
- **Training exposure.**
  - All three sources are public. CEI went public before the newest models' cutoffs, and no hosted model predates Circa.
  - The free check rules out only a large lean toward CEI's released labels, and black-box probes miss some exposure.
  - LeWiDi released CSC test labels in 2025.
- **External.** English only, three sources, short exchanges, and crowd or trained readers rather than texting partners.
- **Researcher.** AI agents designed, ran and analysed the study, the same model family was evaluated, and human review is required before submission.
