> **Rendered draft.** Built by paper/render.py from paper/paper.md and paper/numbers.json. Bold [PENDING] marks a number that waits on a run, a gate or a missing key, never a result. Edit paper.md, not this file. 246 numbers filled, 64 pending, 0 missing.

# Do Language Models Follow the Readers? Forecasting How People Read Indirect Answers, Emotion and Sarcasm

> **Draft for the owner's review, not for release.** Every number sits in double braces and is filled by `paper/render.py` from `paper/numbers.json`, which `analysis_v3.py` builds from the committed results. A number that waits on a run or a decision gate renders as bold PENDING, and [the pending register](tables/pending-numbers.md) names the ticket that fills it. Results gathered before the protocol freeze are exploratory and say so. Nothing here is approved for release (gate G19).

**Other titles held ready.** *Do Language Models Change Their Reading When Readers Do?* and *When Readers Flip. Testing Whether Language Models Change Their Reading of a Reply When People Do.* The title leaves out "subtext", which Ahuja, Li and Lampinen (2026) already use for producing subtext rather than reading it. The benchmark keeps its working name, Subtext Bench, in the body.

**Author.** To be confirmed by the owner. Section 8 discloses the AI assistance behind every part of this draft.

## Abstract

This is a secondary analysis of three public datasets. The same short reply can read as yes under one question and as no under another. We ask whether language models follow such flips in how people read a reply, and hold steady when people hold. Each model forecasts how a hundred readers would split across the answer options, and the forecast is scored with the Brier score against held-out reader votes from Circa for indirect answers, CEI for emotion and CSC for sarcasm. Every score is read against yardsticks that barely read the text, such as a word counter that sees only the reply. In checks run before the protocol froze, on items already seen, four frontier models beat that word counter on indirect answers by .107 to .161 in loss and got both readings right on 40 to 43 of 46 confirmed flips, counting an unusable answer as a miss, where four smaller models had got 13 to 19 under a fixed answer order. Shuffling the answer order alone raised one small model's loss from .516 to .671 and cut its flips from 15 to 7, and it moved 6 of the 6 other models first run in a fixed order materially on at least one test. Under shuffled orders 4 of the 4 pilot models and 3 of the 3 older controls scored worse than that word counter, so answer order is a first-order threat to these measurements. On **[PENDING]** fresh flips held out from discovery, the lineup's flip discrimination exceeds that of a word counter reading the question and the reply by **[PENDING]** **[PENDING]**, which gate G18 reads as story **[PENDING]**. On emotion 11 of the 11 models run under shuffled orders score worse than a label mix that never reads the scenario (.834), so emotion is reported as a diagnostic of how models lean and never as a ranking. The small emotion and sarcasm panels limit every claim. Table T2 lists the model versions.

## 1. Introduction

Someone asks "Coming to dinner?" and gets back "I have to work late". Most readers hear a no. Asked "Busy tonight?", the same reply reads as a yes. A reader who follows the conversation changes their reading of the reply when the question changes, and keeps it when a change in the question makes no difference to the answer. This exchange is invented, and Figure F1 draws it.

The project began with a narrower question, whether a model hears the reluctance in a reply such as "oh i can do it i guess". Public data can't answer that. Among Circa's 34,268 answers only 12 contain "I guess" and 24 contain "whatever", and no public dataset we found rates agreement, reluctance and irritation separately on the same message. This paper asks a broader question that public votes can answer. Does a model change its forecast of readers when readers change, and hold it when they hold?

Two results would count against the hypothesis that a model follows readers. A model that changes its reading whenever any context changes would break stable pairs about as often as it follows flips, and score near zero on flip discrimination. A model that does no better than a word counter reading the question and the reply would show no gain over that counter. Section 4.4 fixes both as tests before the confirmatory run.

The paper asks four questions.

- **RQ1, the lead.** When readers' reading of the same reply flips between two questions, does the model's forecast flip too, and does it hold when readers hold?
- **RQ2.** Beyond the question, does seeing the setting improve forecasts of how readers split on indirect answers?
- **RQ3.** Are the reader splits models state for emotion and sarcasm calibrated, and do they carry signal beyond forecasts that never read the text?
- **RQ4, exploratory.** How much do answer order, the wording of the emotion question, call settings, thinking effort, run-to-run noise and possible training exposure move the answers above?

It makes five contributions, each of which holds whichever way the main run comes out.

1. **A flipped-meaning test built from real human-written exchanges.** A flip counts only when reader votes that played no part in choosing the pair confirm it, and each flip has a matched stable pair, so a model that never changes and one that always changes both score zero.
2. **Free yardsticks on every test, and what they show.** On indirect answers a word counter reading only the reply beat three of the four pilot models. On emotion a label mix that never reads the scenario beats every model, while each model still adds a small real signal beyond it.
3. **An evaluation of 22 current and older models** under one frozen protocol with balanced answer orders and per-model settings, reported as simultaneous rank sets with the smallest gap worth reporting stated for each test.
4. **Measurement findings that move scores, each with its size.** Answer order, the perspective wording of the emotion question, call settings and thinking, arithmetic slips and abstentions, reduced-view wording that made one model decline, and letter-probability scoring of local models.
5. **A release of aggregates only**, with runner code, frozen protocols and a local dashboard, and no per-item data.

The one-sentence finding is chosen by gate G18 from four sentences written before the run (protocol section 17), and is story **[PENDING]** until that run reports.

## 2. Related work

We compare the closest work by what stays fixed, who judged the text and how disagreement enters the score. Every source below links to its paper and is a row of [the precedent map](../docs/precedents.md) or of the evidence notes it draws on. Ticket T-011 has a reviewer open every source before submission, and works named without a link are still to be confirmed (T-059).

**Forecasting disagreement.** Readers keep disagreeing as more ratings arrive and as context changes ([Pavlick and Kwiatkowski 2019](https://aclanthology.org/Q19-1043/)), and models barely beat chance where readers split ([Nie, Zhou and Bansal 2020](https://aclanthology.org/2020.emnlp-main.734)). Surveys treat that variation as signal rather than noise ([Uma and colleagues 2021](https://jair.org/index.php/jair/article/view/12752), [Plank 2022](https://aclanthology.org/2022.emnlp-main.731)), and calibration measured against a majority label is unreliable where readers disagree ([Baan and colleagues 2022](https://aclanthology.org/2022.emnlp-main.124)). The LeWiDi 2025 shared task scores only reader splits and already includes CSC ([Leonardelli and colleagues 2025](https://aclanthology.org/2025.nlperspectives-1.16)). Asking a model to state the split in text is standard and fits people better than sampling ([Meister, Guestrin and Hashimoto 2025](https://aclanthology.org/2025.naacl-long.2)), and models fit human disagreement worst where people disagree most ([Lee, An and Thorne 2023](https://aclanthology.org/2023.emnlp-main.278)). Two cautions apply here. Few labels per item make vote shares untrustworthy ([Gruber and colleagues 2024](https://aclanthology.org/2024.unimplicit-1.2)), and part of the spread is plain error ([Weber-Genzel and colleagues 2024](https://aclanthology.org/2024.acl-long.123)). DeMeVa, Opt-ICL, Ni (2026), Inoshita (2026) and Calibrate Don't Retrain are named in the outline and still need confirmed links.

**Implicature and pragmatics.** Circa collects readings of indirect answers to yes or no questions, and its authors found an answer-only model reached 81.7% on relaxed labels, so the reply alone often suffices ([Louis, Roth and Radlinski 2020](https://aclanthology.org/2020.emnlp-main.601)). Our reply-only word counter repeats that check. DRInQ keeps the question fixed and varies the context ([Arai and Ren 2026](https://aclanthology.org/2026.acl-long.1597/)), the closest design to ours. PaCE pairs literal and pragmatic contexts for the same utterance ([Li and colleagues 2026](https://aclanthology.org/2026.findings-acl.959.pdf)), ImplicatureX adds follow-ups that weaken, strengthen or leave an inference unchanged ([Spinoso-Di Piano and colleagues 2026](https://aclanthology.org/2026.emnlp-main.139.pdf)), [Hu and colleagues 2023](https://aclanthology.org/2023.acl-long.230.pdf) compare models with people on pragmatic phenomena, and [Lombardi and Lenci 2026](https://aclanthology.org/2026.lrec-1.389/) argue that studies of indirect meaning wrongly assume one correct reading. None of these scores against held-out reader votes with matched stable pairs. The PUB benchmark and Ruis and colleagues (2023) are named in the outline and still need confirmed links.

**Minimal pairs and invariance.** Contrast sets change an input a little to flip its label ([Gardner and colleagues 2020](https://aclanthology.org/2020.findings-emnlp.117)), and CheckList pairs directional tests with invariance tests ([Ribeiro and colleagues 2020](https://aclanthology.org/2020.acl-main.442)), the same split as our flips and stable pairs. Related designs include counterfactual edits ([Kaushik, Hovy and Lipton 2020](https://arxiv.org/abs/1909.12434)), twin sentences scored together ([Elazar and colleagues 2021](https://aclanthology.org/2021.emnlp-main.819)) and BLiMP's minimal pairs ([Warstadt and colleagues 2020](https://aclanthology.org/2020.tacl-1.25)). Holding a text fixed while changing uninformative context moves model outputs a lot ([Kumar and colleagues 2026](https://arxiv.org/abs/2603.23485)), which is why stable controls matter. Gardner and colleagues also warn that a contrast set can only show failure, so a high score means no failure was found. Twin tests are beaten within a few years ([Kocijan and colleagues 2023](https://doi.org/10.1016/j.artint.2023.103971)), and sets built to be hard say nothing about how common the hard case is ([Bowman and Dahl 2021](https://aclanthology.org/2021.naacl-main.385)).

**Answer order.** Models favour option positions and IDs, and permuting options exposes and corrects it ([Zheng and colleagues 2024](https://arxiv.org/abs/2309.03882)). Reordering options opens large gaps ([Pezeshkpour and Hruschka 2024](https://aclanthology.org/2024.findings-naacl.130)), can flip which system wins ([Wang and colleagues 2024](https://aclanthology.org/2024.acl-long.511)), moves leaderboard ranks ([Alzahrani and colleagues 2024](https://aclanthology.org/2024.acl-long.744)), and once randomised pushes survey answers toward uniform ([Dominguez-Olmedo, Hardt and Mendler-Dunner 2024](https://arxiv.org/abs/2306.07951)). People show order effects too ([Krosnick and Alwin 1987](https://web.stanford.edu/dept/communication/faculty/krosnick/docs/1987/1987%20an%20evaluation%20of%20a%20cognitive%20theory%20of%20response-order%20effect.pdf)).

**Emotional intelligence and theory of mind.** CEI rates emotions in passive aggression, mixed signals, deflection, sarcasm and strategic politeness ([Chun and colleagues 2026](https://arxiv.org/abs/2603.09993v1)). EQ-Bench rates emotional intelligence partly through a judge model reading model replies ([EQ-Bench 4](https://github.com/EQ-bench/eqbench4)), where we score every forecast against people. EIBench, SimpleToM and TactfulToM are named in the outline and still need confirmed links.

**Statistics for many models.** Clustered errors on popular evaluations run more than three times the naive ones ([Miller 2024](https://arxiv.org/abs/2411.00640)). Rank sets from simultaneous pairwise tests ([Mogstad and colleagues 2024](https://doi.org/10.1093/restud/rdad006)) replace leaderboards, since bootstrapped ranks can mislead when models are nearly tied ([Hall and Miller 2009](https://doi.org/10.1214/09-AOS699)). Two-way clustering follows [Cameron, Gelbach and Miller 2008](https://www.nber.org/papers/t0344).

**Training exposure.** A model's cutoff works as a natural experiment ([Roberts and colleagues 2024](https://arxiv.org/abs/2310.10628), [Li and Flanigan 2024](https://arxiv.org/abs/2312.16337)), and contamination shows as one benchmark inflated against a reference for the same skill ([Dekoninck, Mueller and Vechev 2024](https://arxiv.org/abs/2405.16281)). Black-box probes such as guided completion ([Golchin and Surdeanu 2024](https://arxiv.org/abs/2308.08493)) miss some exposure, and a before-and-after gap can appear with no memorisation at all ([Das, Zhang and Tramer 2025](https://arxiv.org/abs/2406.16201)).

**The name overlap.** Ahuja, Li and Lampinen (2026) study models producing subtext. We study models forecasting how people read it, and the title leaves the word out to avoid confusion. Their link is still to be confirmed.

## 3. Data and design

### 3.1 Sources

Three public datasets supply every vote (Table T1). [Circa](https://github.com/google-research-datasets/circa) has been public since 2020. Its README names CC BY 4.0 while linking BY-SA 4.0, a conflict its authors have not yet been asked about (T-015 drafts the question), and the release works around it by publishing aggregates only. CEI's vote files went public in February 2026 under CC BY 4.0 for data and MIT for code ([replication repository](https://github.com/jon-chun/cei-tom-dataset-base)). CSC, the [Conversational Sarcasm Corpus](https://github.com/CoPsyN/CSC), has been public since 2024 under MIT. Sarcasm-Friends lists no licence and stays out of every run.

### 3.2 From source to scored items

**Indirect answers.** 100 Circa pairs, 200 rows, keep the reply and setting fixed and change only the question. They were picked by hash without reading votes, with 5 reader votes per row. The confirmatory version of this test uses **[PENDING]** fresh rows that share no row, reply or question with any earlier set (protocol section 2).

**Flipped meaning.** A screen read two votes per row and kept 50 pairs where readers seemed to flip and 50 where they seemed to hold, and 3 other votes per row score them. By exact top labels 46 shift pairs are confirmed flips and 49 control pairs are confirmed stable. By the sides rule of Section 4.4 the count of confirmed flips is 48. Selecting with some votes and scoring with others keeps selection from leaking into the score ([Kriegeskorte and colleagues 2009](https://doi.org/10.1038/nn.2303)). The pairs come from one greedy hash order, and other orders keep 31 to 45 of the same screened shifts (methods audit M22). Because these pairs shaped the study, every result on them is exploratory. The confirmatory test uses **[PENDING]** fresh flips with **[PENDING]** matched stable pairs, if gate G3 finds enough.

**Emotion.** All 300 CEI scenarios, 3 readers each, across five subtypes. Each subtype was rated by one fixed trio of trained readers with strong personal label habits (M01), so the subtype's label mix mixes the kind of scenario with its trio's habits.

**Sarcasm.** 256 CSC replies from 128 writers, one to a best friend and one to a colleague, rated by 4 observers each. The replies share far fewer situations than writers, so intervals cluster two ways (Section 4.5).

### 3.3 Who saw what

Circa readers always saw the full exchange, so reduced views measure forecasting full-context readers from less information, not how readers shift. Models saw one user message with the exchange and the answer options in one of the balanced orders, never the dataset's name, row ids, votes, labels or the other member of a pair. CEI readers were told surprise includes confusion while models were not, and CEI's written instructions say speaker where its sample screen says listener.

### 3.4 Release

Only aggregates leave the private repository. Every example in this paper, the dashboard and the figures is invented, and T-055 checks each against Circa, CEI and CSC by exact and near match.

## 4. Systems and analysis

### 4.1 Models and settings

The lineup holds 22 models in two classes (Table T2). Class A, the seven models first run in a fixed order, keeps the pilot's settings, temperature zero with thinking off and a short token cap, so they stay comparable with the pilot and the drift check. Class B runs every other model at the lowest thinking level it accepts with the provider's default sampling. Every setting is written per model in study.toml, and the runner refuses any other (T-018). A claim names models and their settings together, as model-plus-setting bundles ([Liang and colleagues 2023](https://arxiv.org/abs/2211.09110)). Whether settings alone move scores is measured by a bridge that runs Claude Opus 4.5 and GPT-5.4 under both classes and with thinking on (T-026, gate G8, outcome **[PENDING]**).

### 4.2 Prompt, answer orders and scoring

Each prompt asks how a hundred readers would split across the options and requires a bracketed list of whole numbers adding to a hundred, prompt version 2.0. Each unit, a pair, scenario or writer, shows one of 16 balanced orders of an eight-option list, or one of 2 for sarcasm, the same for every model, and the order is undone before scoring ([Zheng and colleagues 2024](https://arxiv.org/abs/2309.03882)). Balanced orders spread a position lean across items and undo it. They don't remove it.

**A worked score.** Suppose an invented two-option item drew 3 yes votes and 1 no vote, and a model forecast 70 percent yes and 30 percent no. The Brier loss averages, over the votes, the squared distance between the forecast and each vote, and comes to .380, against .500 for an even split. Lower is better. An even split scores .875 on eight options.

**Unusable answers.** A forecast whose numbers add to something other than a hundred is rescaled in the main score and charged the worst score in a strict sensitivity row, and a claim stands only when both agree. Abstentions, refusals and unanswered rows are charged the worst score. A reply cut off at the token cap or a timeout is a harness failure, asked again rather than scored (protocol section 11).

### 4.3 Yardsticks

Every score sits beside forecasts that never use a language model, computed on the same rows ([Poliak and colleagues 2018](https://aclanthology.org/S18-2023/), [Gururangan and colleagues 2018](https://aclanthology.org/N18-2017/)). They are an even split, the usual mix of votes, the mix within the same setting, subtype or situation, and naive Bayes word counters trained on about 152,000 Circa votes from the other settings, reading the reply alone or the question and reply. The primary yardstick is the reply-only counter with repeated replies removed on indirect answers (.457), the question-and-reply counter on flipped meaning (.563), the same-subtype mix on emotion (.834) and the situation rate on sarcasm (.448). Two further references, readers predicting each other and the noise floor, are drawn on every chart as values no model can reach, never as ceilings ([Nie, Zhou and Bansal 2020](https://aclanthology.org/2020.emnlp-main.734)). Some yardsticks borrow information no model has, which makes them floors rather than rivals ([Feng, Wallace and Boyd-Graber 2019](https://aclanthology.org/P19-1554/)).

### 4.4 Flip discrimination and the lead test

Circa's answers fall on three sides. Yes, probably yes and yes under conditions are the yes side, no and probably no are the no side, and in the middle, unsure and other are neutral. A model's side on a row is whichever of yes or no holds more of its probability, unless the neutral side holds more than both. On a confirmed flip a model **follows** when its sides match readers' on both rows. On a confirmed stable pair it **breaks** when its two sides are yes and no. Flip discrimination is d, the share of flips a model follows minus the share of stable pairs it breaks. A model that never changes scores zero, and one that changes at random in both kinds of pair scores below zero. An unusable row counts against the model.

The lead number L is the mean of d over every eligible lineup model, each with equal weight, minus the d of the word counter reading the question and the reply. The claim is that L is above zero, and it needs the 95% interval above zero. Gate G18 then picks one of four pre-written stories from five comparisons tested together under Holm correction. S1 is the frontier models' mean d minus the counter's, S2 the frontier mean minus Claude Opus 4.5, S3 the frontier mean minus the older hosted controls, S4 the older controls minus the counter and S5 the pilot anchors minus the counter. Story B, checked first, holds when S1 passes and S2 doesn't in the frontier's favour. Story A holds when S1, S2 and S3 all pass. Story C, futility, holds only when L, S1, S4 and S5 all fail and the upper end of L's interval sits below the flip margin of .10. Story D is everything else (protocol sections 7 and 15).

### 4.5 Statistics

Intervals are percentile bootstraps on row-by-row paired differences, 10,000 draws, seed 42 ([Miller 2024](https://arxiv.org/abs/2411.00640)). Whole units are redrawn within strata, Circa pairs within setting, flip pairs within the flip and stable groups, CEI scenarios within subtype and CSC writers. One set of draws per test serves every model and yardstick, so comparisons stay paired. Each test is its own Holm family, and a model **beats** a comparator when its Holm-adjusted p is below .05 in its favour. Two one-sided tests against the smallest gap worth reporting decide **no meaningful difference**, and anything else reads **can't tell**. Rank sets come from the step-down max-t method of [Mogstad and colleagues 2024](https://doi.org/10.1093/restud/rdad006) and hold for the whole table at once. No chance of being best is reported. Sarcasm claims must also hold under a two-way clustered interval for writers crossed with situations ([Cameron, Gelbach and Miller 2008](https://www.nber.org/papers/t0344)), and CEI's reader dependence is shown by dropping one reader at a time, since its readers can't be resampled. The code is `stats.py`, tested on simulated data with planted gaps.

**The smallest gap worth reporting** is the larger of a fixed bar and twice the measured instability (protocol section 10). The fixed bars are .063 on indirect answers, .074 on flipped-meaning loss, .020 on emotion and .016 on sarcasm, each a tenth of the distance from the even split to the noise floor. With the instability measured on the repeat-and-reversed subset of 224 items, the gaps are **[PENDING]**, **[PENDING]**, **[PENDING]** and **[PENDING]**. The flip margin is .10, about five flips in fifty, named as chosen for resource reasons.

**Power.** The gaps the lineup can detect four times in five are **[PENDING]**, **[PENDING]**, **[PENDING]** and **[PENDING]** on the four tests. The methods audit's figures for all pairwise tests, .137, .162, .069 and .105, are an upper reference only. As a planning calculation, not a result, one comparison of a frontier model against Claude Opus 4.5 on 50 fresh flips, at the follow rates measured under shuffled orders of .908 and .522 and assuming independent success on each pair, has >99% power alone and >99% inside the five-test story family. Power for L itself is **[PENDING]** (gate G13, **[PENDING]**).

### 4.6 What was fixed when

Rules were committed to the repository before the results they govern were scored, and the paper says "committed before scoring", never "preregistered" ([Nosek and colleagues 2018](https://doi.org/10.1073/pnas.1708274114)). Three timing facts qualify that. The frontier check's runs began four minutes before its pass rule was committed, though no answer was scored before the commit. The local-model part of the older-model rule was committed after GPT-2's letter scores existed, so it reads as written after the fact. The position-lean rule for gate G2 was written after the shuffled reruns had shown every fixed-order model scoring worse under shuffled orders, though before any table of probability by listed position was built. Choices made after seeing the pilot or the audit are disclosed as such, including the sides rule, flip discrimination as the lead, cross-fitted softening, rescaling slips, balanced orders, the primary yardsticks, the anchor, the smallest-gap bars and the flip margin ([van den Akker and colleagues 2021](https://doi.org/10.15626/MP.2020.2625)). Results on reused items that depend on them are exploratory.

## 5. Results

### 5.1 Coverage, compliance and cost

The run and diagnostics files record $29.89 of model spend against a $100 budget. The research story's ledger, last updated before the shuffled reruns, stood at $30.82 and also counts trials and format checks the files leave out. The first pilot returned 7,776 hosted responses from 4 models for $0.81. In the main run, **[PENDING]** models clear the 95% usable floor on every test, with **[PENDING]** arithmetic slips and **[PENDING]** cut-off replies before retries. The final spend is **[PENDING]**.

### 5.2 Following the readers (RQ1)

**Before the freeze, exploratory.** On the discovery flips, the four pilot models in a fixed order got both readings right on 13 to 19 of 46 confirmed flips. The older hosted controls got 14 (GPT-4o mini), 19 (GPT-4o) and 32 (Claude Opus 4.5) under the same fixed order. Under shuffled orders on the same pairs the four frontier models got 40 to 43, the pilot models 7 to 18 and the older controls 3 to 24, Claude Opus 4.5 falling from 32 to 24. The question-and-reply word counter gets 9 flips and 37 of 49 stable pairs right, and the reply-only counter, which never changes within a pair, gets no flips and 41 stable pairs. Figure F2 plots these counts. On the pilot's four models the second audit found L at +.272 [.069, .474] by sides and +.118 [−.081, +.314] by exact labels, so the definition alone decided whether that interval cleared zero.

![Figure F2, proxy](figures/f2-flips-both-right-against-stable-pairs-missed.svg)

**Figure F2 (proxy).** Share of confirmed flips with both rows right against share of stable pairs not both right, from saved exact-label counts. Far right and low is best. Fixed and shuffled rows share this plot only with their order named. The planned axes, flips followed and stable pairs broken by sides, need the per-pair records of the version 3 scorer (T-033).

**Confirmatory.** On **[PENDING]** fresh flips and **[PENDING]** stable pairs, L is **[PENDING]** **[PENDING]**. The five story legs are S1 **[PENDING]**, S2 **[PENDING]**, S3 **[PENDING]**, S4 **[PENDING]** and S5 **[PENDING]**, and gate G18 picks story **[PENDING]**. Whether the flip count sits at its ceiling for the frontier models (gate G17) is **[PENDING]**.

### 5.3 Indirect answers and the setting effect (RQ2)

**Against the yardsticks.** In the frontier check, under shuffled orders on reused rows, GPT-6.3 Astra scored .281, Gemini 4 Carbon .283, Claude Fable 5.2 .293 and Claude Opus 5.5 .334. Against the reply-only word counter (.441) the gaps were −.161 [−.206, −.117], −.158 [−.206, −.112], −.148 [−.195, −.103] and −.107 [−.160, −.053]. Of the 4 frontier models, 4 passed both legs of the frontier rule, and restated in one Holm family of 8 comparisons, 8 still pass, with the largest adjusted p at <.001 under a normal approximation (Table T7). In the fixed order, on the same rows, GPT-4.1 mini scored .591, Claude Haiku 4.5 .516, DeepSeek V4.1 Flash .534 and Gemma 4 31B .464, and the older controls GPT-4o mini .572, GPT-4o .491 and Claude Opus 4.5 .429. 6 of these 7 fixed-order rows score worse than the primary yardstick as point estimates. Under shuffled orders the same seven models scored .602 to .714 for the pilot models and .507 to .765 for the older controls, and 4 of 4 and 3 of 3 sit above the primary yardstick as point estimates, against 0 of the 4 frontier models. Claude Opus 4.5's gap to the reply-only counter under shuffled orders is +.066 [−.015, .151], an interval that crosses zero. Table T3a holds the shuffled rows, and fixed-order rows sit in appendix tables A1 to A4, never compared with shuffled ones. In the main run **[PENDING]** of **[PENDING]** eligible models beat the primary yardstick.

**The setting effect.** Seeing the question helped every pilot model. Full view minus reply-only view was −.229 [−.286, −.168] for GPT-4.1 mini, −.179 [−.251, −.108] for Claude Haiku 4.5, −.270 [−.353, −.191] for DeepSeek V4.1 Flash and −.952 [−1.107, −.793] for Gemma 4 31B (Figure F3). Part of that gain is calibration, since reply-only forecasts put far more on the hedge labels than readers did (M11). Gemma's large gain mostly comes from declining 65 reply-only prompts that mentioned a question they didn't show (M26), which prompt version 2.1 addresses (gate G9, **[PENDING]**, declines under version 2.1 **[PENDING]**). Adding the setting beyond the question helped no model clearly. Full view minus question-and-reply view was −.015 for GPT-4.1 mini, +.015 for Claude Haiku 4.5, +.059 for DeepSeek V4.1 Flash and −.016 for Gemma 4 31B as point estimates, and only DeepSeek's change, +.059, had an interval clear of zero, in the direction of the setting hurting (M19).

![Figure F3](figures/f3-setting-effect-on-indirect-answers.svg)

**Figure F3.** Full view minus a reduced view on indirect answers, negative favouring more context. Coloured points carry the run files' paired intervals. Grey points are full minus question and reply, point estimates only.

### 5.4 Emotion and sarcasm (RQ3)

**Emotion is a diagnostic.** An even split scores .875, the usual mix within each subtype .834, readers predicting each other .810 and the noise floor .676. Raw, 9 of the 9 models run in the fixed order scored worse than an even split, from .892 to 1.024, with GPT-6.3 Astra at 1.010 and Claude Opus 5.5 at .937. Under shuffled orders 11 of 11 models scored worse than an even split, from .887 to 1.062. With the speaker wording, raw emotion loss partly ranks how boldly a model bets. In the fixed answer order, softened toward an even split by one weight shared by 6 systems, all of them landed between .858 and .869 on the 290 scenarios all of them answered, beside .854 for the usual mix. Blended toward the same mix they are compared with, most models add a small real amount beyond it (M07). On the 43 scenarios where all three readers agreed, always saying sadness matches 15, about as often as the models' favourites (M02). Figure F4 shows the ladder and Figure F6 each model's confidence against the share of votes its favourite drew. Leans toward particular emotions (Figure F9) and the split of each score into calibration and signal (Figure F5) are pending.

![Figure F4](figures/f4-emotion-calibration-ladder.svg)

**Figure F4.** Raw emotion loss per model, and in grey the loss after softening by one shared weight. Dashed lines mark the even split, the same-subtype mix, readers predicting each other and the noise floor, the last two out of any model's reach. Never a ranking.

![Figure F6](figures/f6-confidence-on-emotion.svg)

**Figure F6.** Each model's mean probability on its favourite emotion against the share of reader votes that emotion drew. Points below the diagonal are overconfident.

**Sarcasm.** The situation rate, forecasting each reply from other writers' replies in the same situation without reading it, scores .448. In the fixed order DeepSeek V4.1 Flash scored .442, Gemma 4 31B .471 and Claude Opus 4.5 .429. Under shuffled orders the 11 models ran from .386 to .546, the frontier models from .386 to .458, and 6 of the 11 sit above the situation rate as point estimates. Sarcasm intervals against the situation rate need the two-way interval and wait on the version 3 analysis. Two-way clustering matters here. Claude Haiku 4.5's context gain on sarcasm has a one-way interval clear of zero, but its two-way interval runs from −.129 to +.012 (M21). The error bars read "more sarcasm than observers heard" and "less than observers heard", since writers sometimes disagree with observers (M16). In the main run **[PENDING]** of **[PENDING]** eligible models beat the situation rate.

### 5.5 Robustness (RQ4)

**Answer order.** Claude Haiku 4.5 at pilot settings scored .516 on indirect answers in the fixed order and .671 under shuffled orders, a change of +.154, and on flipped meaning its loss rose by +.258. The order bridge then reran every model first run in a fixed order with shuffled orders on the same items. On indirect answers the change was +.123 [.058, .185] for GPT-4.1 mini, +.168 [.115, .224] for DeepSeek V4.1 Flash, +.138 [.068, .212] for Gemma 4 31B, +.193 [.147, .242] for GPT-4o mini, +.123 [.046, .199] for GPT-4o and +.079 [−.006, .158] for Claude Opus 4.5. A change counts as material when it passes .02 with its interval clear of zero. Besides Claude Haiku 4.5, 6 of the 6 models had a material change on at least one test, 15 of 28 model-and-test cells in all, and the change reversed 11 pairwise orderings among fixed-order models. Gate G5's committed rule makes order a headline measurement finding when it is met, and on these numbers it is met, with the recorded outcome **[PENDING]**. Emotion and sarcasm moved far less than indirect answers and flipped meaning (Table T5). Earlier, reversing the answer list on 10 pilot items raised loss by +.093 [.008, .201] pooled (M05). Whether Haiku's drop is a harness error or a position lean is gate G2. The count of saved shuffled prompts that failed to match their stored order is 0. Under the committed lean rule, 1 of 11 models showed a clear lean toward or away from one listed slot, and Claude Haiku 4.5's largest was −.059 [−.095, −.025] in slot 8 (clear lean, no). The recorded outcome is **[PENDING]**. Figure F7 shows every model saved under both orders.

![Figure F7](figures/f7-answer-order.svg)

**Figure F7.** Full-view loss under the fixed and the shuffled answer orders on the same items, for every model saved both ways.

**Wording, settings and thinking.** Listener wording on emotion moved loss by −.046 [−.064, −.029] for GPT-4.1 mini and −.019 [−.042, .002] for Claude Haiku 4.5, negative meaning the listener wording fit readers better. Of the 4 models, 3 passed the committed threshold, which needs both, so the rule for gate G6 is met, with the recorded outcome **[PENDING]**. Emotion probability follows the listed slot or the label as gate G7 decides, **[PENDING]**. The settings bridge moved loss by at most **[PENDING]** for Claude Opus 4.5 and **[PENDING]** for GPT-5.4. Raising thinking from lowest to high on flipped meaning changed loss by **[PENDING]** for GPT-6 Luna, **[PENDING]** for Claude Haiku 5.5 and **[PENDING]** for Gemini 4 Hydrogen. Published work points both ways on thinking and social reading, so no direction was predicted ([Sprague and colleagues 2025](https://arxiv.org/abs/2409.12183), [Gong and colleagues 2026](https://arxiv.org/abs/2602.10625), [Mei and colleagues 2026](https://aclanthology.org/2026.findings-eacl.178)).

**Noise and drift.** Repeat noise on the subset is **[PENDING]**, **[PENDING]**, **[PENDING]** and **[PENDING]** on the four tests, and order noise **[PENDING]**, **[PENDING]**, **[PENDING]** and **[PENDING]**. Drift across the main run was **[PENDING]** for Claude Haiku 4.5 and **[PENDING]** for GPT-4.1 mini, which catches changes to those two models only.

**Training exposure.** No hosted model predates Circa. The free check on the 94 CEI scenarios where all three readers disagreed found no lean toward the released labels, with gaps from −.025 to +.024 and no interval excluding zero (M35), which rules out only a large lean. The Circa probes flagged **[PENDING]** (gate G10, **[PENDING]**), CEI flagged **[PENDING]** (gate G16, **[PENDING]**), and the newer-minus-older gain on CEI minus the same gain on Circa is **[PENDING]** (Table T4). Results read "found evidence" or "found none", never "clean".

**Letter-scored local models.** GPT-2 and Mistral 7B Instruct v0.2 can't follow the answer format, so they are scored by the probability of each answer letter in their own table (TL), never ranked with direct forecasts ([Gu and colleagues 2025](https://aclanthology.org/2025.findings-naacl.282)). GPT-2 scored .502 on sarcasm, next to the even split's .500, while putting only .012 of its next-word probability on the letters and shifting by .788 when the letter order flipped. Averaging the two orders flattens a forecast that only prefers a position onto the even split, so that score measures position, not reading (M06).

## 6. Discussion

For each finding we name the strongest competing explanation and the result that separates them.

**Reading against answer order.** Claude Haiku 4.5's fall under shuffled orders first showed that a fixed list can make a model look like a reader, and the order bridge found the same in every other model first run in a fixed order. A model that reads should keep its flips whatever the order. The frontier models, first run under shuffled orders, can't be checked that way, so the balanced orders of the main run are what protects their scores. Balanced orders spread a lean across items and undo it, and the position check says how large the remaining lean is.

**Reading against recall.** Circa has been public since 2020, before every hosted model, so frontier models' strength on it could partly be memory of how readers voted. The exposure probes test recall directly, and the fresh flips test whether the gain survives on pairs the models can't have seen as pairs. If frontier discrimination on fresh human-rated question-swap pairs falls toward the word counter, the Circa result would be reported as likely inflated (T-095).

**Reading against label habits.** On emotion a label mix that never reads the scenario beats every model, because each subtype's trio has strong habits a model can't know. The models do read, since shuffling their forecasts among scenarios of the same subtype roughly halves how often their favourite matches a unanimous reading (methods audit), but skewed habits and cautious forecasts bury it. That is why emotion ranks nobody here.

**Reading against calibration.** Part of the gain from seeing the question is calibration, since reply-only forecasts put far more on the hedge labels than readers did. Pulled toward the usual mix, the gain shrinks but keeps its direction (M11). The context gain is therefore reported raw, against a recalibrated reply-only forecast and against the usual mix (T-049).

**Reading against perspective.** CEI's instructions and sample screen disagree on whether readers judged the speaker or the listener. The listener arm measures how much that wording moves forecasts, and no wording is chosen because it fits readers better.

**Following readers is not reading people.** A model forecasts how readers will split. That stated forecast is a measure of what a model knows about readers, not of how the model itself reads ([Meister, Guestrin and Hashimoto 2025](https://aclanthology.org/2025.naacl-long.2)). An optional arm asks for the model's own reading on a subset (T-098). Whether EQ-Bench ranks predict emotion forecasting is a divergent-validity note included only once its numbers are checked on eqbench.com (T-103).

**What remains open.** The question that started the project, whether a model hears reluctance in a firm but grudging yes, is untested by any public data. A second study builds a consented, human-rated set that keeps a real reply fixed under several written histories and rates agreement, reluctance and irritation separately ([the new-set plan](../docs/new-set-sources.md)). Its first step, a game in which the owner writes replies in assigned stances and labels their own meaning, is running privately ([the writer game](../docs/writer-game.md)).

## 7. Limitations

Each limit below either comes from the two audits or is a threat named in the outline, and each says what it does to the claims.

- **Models forecast a hundred readers but are scored against three to five.** Most of each item's loss is readers' own disagreement, which every model shares, so only paired differences carry information (P1, P2).
- **The flips hold clear answers only.** The screen kept rows whose screening votes were plain yes or no, so scored votes are almost all plain, and the flips say nothing about how common flips are in conversation (M14).
- **Most items were seen before the freeze.** Every result on the pilot pairs, the discovery flips, CEI and CSC is a secondary analysis of data already seen. Only the fresh pairs and fresh flips can be confirmatory, and the discovery flips depend on one hash order (M22).
- **Small panels.** CEI has 300 scenarios rated by one fixed trio per subtype, and dropping a reader changes the emotion order. Treating readers as a sample widens emotion intervals about 1.3 times (M20). CSC's replies share far fewer situations than writers (M21).
- **Ranking many models is out of reach for small gaps.** The detectable gaps in Section 4.5 are large, and most pairs of models will read "can't tell" (M04).
- **Settings can't be matched across models.** Several new models can't turn thinking off or take temperature zero. The bridge measures how much that matters, and claims are made about model-plus-setting bundles (P14).
- **One draw per item.** A single answer charges each model its own run-to-run noise, which the second draw on the subset measures (M24).
- **Silent model changes.** Providers can change a model without changing its name, saved Claude records show no finer version, and the drift check covers two models (M31, N7).
- **Hidden thinking.** Judging by its billed tokens, Claude Opus 5.5 almost certainly reasoned privately on 36 of its 300 emotion answers at low effort, which the earlier runner couldn't see per item (M29).
- **Arithmetic slips and abstentions.** 12 of the 24 invalid answers the audit examined were arithmetic slips, which can decide near ties without the rescaling rule (M25).
- **Training exposure.** All three sources are public, the free check rules out only a large lean, black-box probes miss some exposure, and LeWiDi released CSC test labels in 2025 (P11, M35).
- **Letter scores.** Letter-probability scores reward flatness and position, so local models sit in their own table (M06, P13).
- **Timeline.** The frontier runs began four minutes before their rule was committed, the local-model part of the older-model rule was committed after GPT-2's results existed, and the position-lean rule came after the shuffled reruns had been seen (Section 4.6, research story chapter 7b, follow-up protocol).
- **The second audit.** Its full write-up isn't in the repository. The protocol answers five of its findings, and the rest still need verdicts (T-013, gate G4).
- **The researcher.** AI agents designed, ran and analysed the study, and the same model family is among the evaluated models (Section 8).
- **Licences and scope.** Circa's licence is unresolved, everything is in English, and readers were crowd or trained raters rather than the people a reply was meant for.
- **The reluctant-yes question is open.** No public data labels reluctance or irritation, so nothing here speaks to them.

## 8. Ethics, reproducibility and AI assistance

**Data and people.** Every vote comes from public datasets used under their published terms as we read them, credited in Section 3.1, where Circa's licence conflict is stated. No person was recruited and no new human judgment was collected for this paper. Public research text was sent to OpenAI, Anthropic, Google, Sail and Ollama for model forecasts. The repository and every release hold aggregates only, and every example shown is invented.

**Reproducibility.** One command, `python3.12 analysis_v3.py`, rebuilds every table, figure and number in this draft from the committed results, and `python3.12 paper/render.py` fills the draft. The number file records the SHA-256 of every input it read and, for each number, the file and field it came from. The frozen protocol, its commit and the analysis code's commit are recorded in the freeze document (T-035), and costs are in the research story's ledger.

**AI assistance.** AI agents designed, ran and analysed this study and drafted this paper, first an agent in Codex and then Claude Opus 5.5 in Claude Code. Claude Opus 5.5 ran the analysis behind every number here, wrote the analysis code and drafted this text. Claude Opus 5.5 is also one of the evaluated models, as is Claude Fable 5.2 from the same maker. Models favour text written by models, their own family most of all ([Panickssery, Bowman and Feng 2024](https://arxiv.org/abs/2404.13076)), and reviewers from one family share blind spots ([Kim and colleagues 2025](https://proceedings.mlr.press/v267/kim25e.html)). Three things limit the risk. People supply every answer the models are scored against, and no model grades another. Yardsticks and pass rules were fixed before scoring, with the exceptions in Section 4.6. A reviewer from another model family is to check the claims (T-107), and model names are to be hidden behind codes until the frozen analysis has run once (T-033). A human author must review and approve every claim before submission (T-065), and that review has not happened yet. The authors are responsible for all content ([ACL publication ethics policy](https://www.aclweb.org/adminwiki/index.php/ACL_Policy_on_Publication_Ethics)).

## Appendices

**A. The first pilot**, prompt version 2, fixed order, temperature zero with thinking off, as a historical panel ([Table T6](tables/t6-the-first-pilot-reproduced.md)).

**B. Fixed-order rows**, the pilot models, the older hosted controls and the first emotion run of two frontier models, never compared with shuffled rows ([A1](tables/a1-indirect-answers-fixed-answer-orders.md), [A2](tables/a2-flipped-meaning-fixed-answer-orders.md), [A3](tables/a3-emotion-fixed-answer-orders.md), [A4](tables/a4-sarcasm-fixed-answer-orders.md)).

**C. Letter-scored local models** with their letter share and order shift ([Table TL](tables/tl-letter-scored-local-models.md)).

**D. Main results under shuffled orders**, with a PENDING row for every planned model not yet run ([T3a](tables/t3a-indirect-answers-shuffled-answer-orders.md), [T3b](tables/t3b-flipped-meaning-shuffled-answer-orders.md), [T3c](tables/t3c-emotion-shuffled-answer-orders.md), [T3d](tables/t3d-sarcasm-shuffled-answer-orders.md)), the datasets ([T1](tables/t1-datasets.md)), the models ([T2](tables/t2-models.md)), exposure ([T4](tables/t4-possible-training-exposure.md)) and robustness ([T5](tables/t5-robustness.md)).

**E. Every comparison**, the frontier check restated with Holm ([Table T7](tables/t7-the-frontier-check-restated-with-holm.md)), and the version 3 comparisons once the per-row scores exist.

**F. Sarcasm beside LeWiDi 2025**, described in words until the metrics match, since LeWiDi scores Wasserstein distance on CSC's original six-point ratings.

**G. Subtype tables**, descriptive only, since each CEI subtype had its own trio of readers (T-045).

**H. The prompt template**, shown with invented content only, in the release package (T-068).

**I. Figures still pending.** F5, the split of each score into calibration and signal, F8, settings and thinking, F9, emotion leans, and F10, rank sets, wait on the tickets named in [the pending register](tables/pending-numbers.md). Their placeholder files carry STUB in their names.

![Figure F1](figures/f1-the-design.svg)

**Figure F1.** The design, with an invented exchange. A flip keeps the reply and setting and changes only the question. Two votes per row pick the pair and three other votes score it.
