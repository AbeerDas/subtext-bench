# The research story so far

This is the running story of Subtext Bench. It records what we expected, what we found, and every pivot, with the reason and the evidence behind each. It is written for a reader who was not there. Add a new dated entry at each checkpoint and never rewrite an old one, except to correct a fact, which gets a note. Times are Pacific (PST).

## How to read this file

Each chapter follows the same shape. **What we thought** before the step. **What we did.** **What we found**, with numbers. **What changed**, meaning the pivot and why. The [tickets](../TICKETS.md) hold what comes next, and the [context file](../CONTEXT.md) holds the current state.

## 1. Where it started, 17 December

**What we thought.** The owner wanted to know whether AI models have the social sense to read situations like university politics, passive aggression and status games. The sharpest example was ordinary texting. Someone asks "Can you pick up the cake?" and gets back "Oh I can do it I guess." A literal reader hears a yes. A socially aware reader also hears reluctance, and a good one does not invent anger that isn't there.

**What we did.** A planning conversation looked for existing work and wrote an eight-page research plan, [Reading Between the Lines](Reading_Between_the_Lines.pdf). It found close relatives. Circa collects human readings of indirect answers. DRInQ varies context around the same question. CEI rates emotions in passive aggression, mixed signals and politeness. EmoBench, EQ-Bench and SOTOPIA test emotional intelligence in other ways.

**What changed.** Three early decisions came out of that plan.
- **Public data first, no recruiting.** Writing realistic texts with AI risks circular, unnatural material, and recruiting people needs time and consent. So the first study uses data people have already rated.
- **Score against people, not a judge model.** A model forecasts how 100 readers would split, and the forecast is scored against real readers' votes with a Brier score. This avoids asking one AI to grade another.
- **Keep agreement, willingness and irritation apart.** Saying yes, sounding reluctant and being annoyed are separate judgments, so the motivating example needs all three rated.

The private repository was created at 21:46 (commit `741ac13`).

## 2. The first test in Codex, 17 December evening

**What we thought.** Circa would let us test the "I guess" style of reply directly.

**What we found.** In 34,268 Circa answers only 12 contain "I guess" and 24 contain "whatever." The motivating phrases are far too rare to test. So the question broadened from particular phrases to the general skill of reading between the lines. Does a model change its reading when people change theirs, and hold steady when they hold?

**What we did.**
- **Reproduced the public baselines first.** Five public-data commands matched their archived outputs exactly before any model ran.
- **Built a same-reply comparison.** 100 Circa pairs keep the reply and the setting fixed and change only the question. They were picked by hash, without looking at the votes, so the selection cannot favour any result.
- **Added two more human-rated sources.** CEI for emotions (300 scenarios, three readers each) and CSC for sarcasm (256 replies, four readers each).
- **Tried a tiny local model first.** Qwen3 0.6B failed the answer format on all 100 practice items, so local models got a separate letter-probability method instead.
- **Ran four inexpensive hosted models.** GPT-4.1 mini, Claude Haiku 4.5, DeepSeek V4.1 Flash and Gemma 4 31B, with thinking off at temperature 0. Two providers wrapped their first answer in Markdown, so every model got the same stricter format instruction (prompt version 2). Total $0.81.

**What we found.**
- Seeing the question helped all four models read an indirect answer.
- A harder challenge looked for replies whose meaning flips between two questions, confirmed by readers whose votes the screening never used. On 46 confirmed flips the models got both sides right only 13 to 19 times.
- On emotions, every model scored worse than simply giving every emotion an equal 12.5%.
- Reversing the order of the answer list on 10 items moved forecasts by 20 to 30 percentage points, far more than asking the same question twice.

## 3. Why does guessing evenly win on emotions? 17 December night

**What we thought.** Either the scoring had a bug, or the models were bad at emotions.

**What we found.** No bug. An independent recalculation reproduced every score. The models were overconfident. They bet heavily on one emotion when the three readers often disagreed. The source dataset also contradicts itself, with written instructions that say "speaker" and a sample screen that says "listener."

**What we did.** Froze a set of controls before running them (commit `5ee4cf4`). These were speaker versus listener wording, the source's own guidance, answer order, and named emotions. We also ran two stronger models, GPT-6.3 Astra and Claude Opus 5.5, on the emotion test for $1.18. The Codex session ran out before scoring them.

## 4. Picking up in Claude Code, 18 December after midnight

**What we found.** Both stronger models also lost to the even split (1.010 and .937 against .875). So the problem was not model strength.

**A correction we made.** We first said that softening every model's confidence "by the same rule" let all six beat the even split. An independent review of the new dashboard caught that the softening amount had actually been fitted separately for each model. We reran it with one amount shared by all six. The result held. All six beat the even split, within about 0.01 of each other. The review also found something sharper. None of them beat always predicting the usual mix of emotions (.854). The lesson, kept since, is to have every claim checked by a separate skeptic before it goes on a page.

**What we did.** Built a local dashboard that redraws as results arrive, and saved one results file per run so earlier numbers stay visible after methods change.

## 5. The audit that changed the plan, 18 December

**What we thought.** The tests were basically sound and the next step was to run about 15 newer models.

**What we did.** Before spending on the big run, the owner asked for a hunt for cracks. Seven independent reviewers each looked from a different angle. Every serious finding then went to a skeptic who tried to disprove it with the code and data. In total 45 agents worked on it, and 36 serious findings survived in some form. See the [methods audit](methods-audit.md).

**What we found.**
- **Simple rules matched or beat the pilot models.** A word-counting program that reads only the reply, trained on Circa's other settings, scored .441 on indirect answers. Three of the four pilot models scored worse even with the question and setting in view (.464 to .591). On the flipped challenge, always guessing half yes and half no tied or beat three of four.
- **The emotion test mostly measured the raters.** Each emotion type was rated by the same three students, and each had strong personal habits. Always guessing that type's usual mix scored .834 and beat every model.
- **The context gain was partly an artifact.** The reply-only question mentioned a question it did not show. Gemma mostly declined to answer, which made its gain look huge.
- **Ranking 15 to 20 models was out of reach.** With these sizes two models must differ by a lot before the gap means anything.
- **Answer order mattered.** DeepSeek put 36% on "trust" because it was the last option listed, against readers' 10%.

**What changed. Why we added yardsticks.** A yardstick is a simple guesser that never uses a language model, scored exactly like a model. Without one, a score of .5 means nothing. With one, we can say whether a model reads better than a rule that barely reads. This follows an old practice in NLP of testing against shallow baselines, such as hypothesis-only and majority-class baselines, which exposed tests that rewarded shortcuts. We built `references.py` to compute them on exactly the rows each chart uses, and the dashboard now draws them on every chart.

## 6. Older models, and why GPT-3 was impossible, 18 December

**What we thought.** Testing GPT-3 would show how far models have come.

**What we found.** GPT-3, GPT-3.5, the original GPT-4 and the Claude 1, 2 and 3 models are switched off and cannot be tested by anyone. The oldest callable models are GPT-4o mini and GPT-4o from 2024 and Claude Opus 4.5 from November 2025. Google silently routes its retired Gemini 2.5 names to newer models, so those names cannot be trusted as old.

**What we did.**
- **Wrote the rules down first.** The older-model protocol was committed before any request (commit `0d78489`, 00:46). It included a test for whether newer models had seen the emotion data, since CEI went public in February 2026, after every older model's snapshot.
- **Ran the three older hosted models** on the pilot's exact settings for $3.75.
- **Ran two old open models locally for free.** GPT-2 (2019) and Mistral 7B Instruct (2023) were downloaded with the owner's approval and checked against their published file fingerprints. They cannot follow the answer format, so they are scored by which answer letter they lean toward, in a separate table that is never ranked with the hosted models. The audit showed this method can flatter a model, since averaging two letter orders pushes a two-option forecast to 50/50.

## 7. The frontier check, 18 December

**What we thought.** If even the strongest models could not beat the yardsticks, the public datasets themselves could not tell good readers from bad ones, and the money should go into a new dataset instead.

**Guardrails.**
- **The rule came before the results.** The pass rule was committed before any frontier answer was scored (commit `fb93ad2`, 00:58). A model passes a yardstick when its loss minus the yardstick's, row by row, has a 95% bootstrap interval entirely below zero. Outcome A needed at least two of four frontier models to pass on both tests.
- **Shuffled answer orders.** Each pair saw one of 16 balanced answer orders (`answer_order.py`), undone before scoring, so no model could lean on position.
- **A bridge model.** Claude Haiku 4.5 ran again under the new orders, linking the new run to the pilot.
- **Budget stops.** Each round has a dollar ceiling and a stop file. A one-question trial per model came before the full run.

**What we found. Outcome A.** All four frontier models passed every yardstick on both tests, for $3.80 in total.

| Model | Indirect answers, loss | Gap to word counter [95%] | Flipped pairs both right |
| --- | ---: | ---: | ---: |
| GPT-6.3 Astra | .281 | −.161 [−.206, −.117] | 43 of 46 |
| Gemini 4 Carbon | .283 | −.158 [−.206, −.112] | 40 of 46 |
| Claude Fable 5.2 | .293 | −.148 [−.195, −.103] | 43 of 46 |
| Claude Opus 5.5 | .334 | −.107 [−.160, −.053] | 41 of 45 |

**A surprise.** Under shuffled orders Claude Haiku 4.5 fell from .516 to .671 on indirect answers, worse than the word counter, and its flipped pairs fell from 15 to 7. The pilot's small models had been leaning on where the answers sat in the list. Every earlier model must be rerun with shuffled orders before it is compared with these.

**How we decided it was valid.** The gaps are large, with intervals far from zero. The answer orders were shuffled and undone. The yardsticks were computed on the same rows. The rule was fixed in advance. One model ran both ways as a bridge. So "weak yardstick gaps" turned out to be mostly a problem with the older, smaller models, not with the tests.

## 7b. What the second audit corrected about our own timeline, 18 December 01:20

An independent second audit checked our claims about rules coming before results. Two needed honest correction.

- **The frontier runs began four minutes before their rule was committed.** The runs started at 00:54 and the pass rule landed at 00:58 (`fb93ad2`). No answer was scored until after the commit, so the rule was still fixed before any result was seen. The code that applied it, `answer_order.py` and `references.py`, was only committed at 01:07 (`df6fb0e`). Its fingerprint matches the copy the audit recorded at 01:06, and `answer_order.py` was last changed at 00:54, before the runs. The scorer, `frontier_aggregate.py`, had one edit after its first scoring pass, renaming a field from `view` to `views`. That edit does not touch any number. Every script that called a provider is now committed in `runners/`.
- **The local-model rule came after GPT-2's results existed.** GPT-2's letter scores were saved at 00:37 and the older-model rule was committed at 00:46 (`0d78489`). The audit had also already looked at GPT-2. So the local-model part of that rule reads as a rule written after the fact. The hosted older models, GPT-4o mini, GPT-4o and Claude Opus 4.5, did run after the rule.

**What else it found.** The frontier result stands, and a fake model that always gives the true reader split scored exactly the reader-panel numbers under shuffled orders, which shows the shuffle is undone correctly. The most urgent new item is timing. GPT-4.1 mini, GPT-4o and GPT-4o mini shut down on 14 January 2027 and Claude Opus 4.5 retires on 22 January, so anything needing them must run first. The audit also found that the lineup's ranking statistics are named but not yet defined, and that the money-spending scripts have no tests.

## 8. Realising the original question was untested

**How we found out.** Three signals added up.
- **The phrases are too rare.** 12 "I guess" answers in 34,268.
- **No label for it.** Circa has no label for a firm but reluctant yes, so it scores the owner's reading of "I guess" as partly wrong.
- **Nothing public separates the three judgments.** A search of related work found no public dataset that rates agreement, reluctance and irritation separately on the same message under different histories.

**What changed.** The public tests answer "does a model follow how readers read indirect answers, flips, emotions and sarcasm." The owner's question needs a new set. The plan is to take real messages from sources whose senders agreed to share them, write a few different earlier histories for each, have people check those read naturally, and pay readers to rate agreement, reluctance and irritation separately. Private chats without consent, including screenshots posted online, are out. A search for usable consented sources is under way.

## 9. How we test whether something is valid

These are the checks used throughout, in the order a new result meets them.
1. **Reproduce first.** Rebuild every number from saved records before believing it.
2. **Beat a yardstick.** Compare every score with simple forecasts that never use a language model, on the same rows.
3. **Hold back votes.** Pick hard cases with some readers' votes and score them with other readers' votes, so selection cannot leak into the score.
4. **Shuffle and repeat.** Shuffle answer orders and undo them. Re-ask a fixed subset to measure each model's run-to-run noise.
5. **Write the rule first.** Commit the protocol and pass rule before the results exist.
6. **Separate skeptics.** Give every serious claim to an independent reviewer whose job is to refute it.
7. **Honest uncertainty.** Report intervals that resample whole pairs, scenarios or writers, and report groups rather than a strict ranking when gaps are small.
8. **Invented examples only.** Nothing on a public page quotes the datasets, and every example is checked against them.

## 10. Is it strange that a model built a test of models? 18 December

**The owner's question.** Isn't it odd that a model designed this benchmark, wrote its tools and judged its own work, when it has its own biases?

**The honest answer.** Yes, it is a real risk, and it is a known problem in this field. Models favour text written by models, their own family most of all ([Panickssery, Bowman and Feng 2024](https://arxiv.org/abs/2404.13076)), and tests written by models carry the writer's habits ([Perez and colleagues 2022](https://arxiv.org/abs/2212.09251)). Here the analysis is run by Claude Opus 5.5, and Claude Opus 5.5 and Claude Fable 5.2 are among the models tested.

**What already guards against it.**
- **People supply the answers.** Every score compares a model's forecast with real human readers' votes. No model grades another model's answer anywhere in the tests.
- **Yardsticks and rules come first.** Simple forecasts that never use a language model sit beside every score, and the pass rules were committed before scoring.
- **The results don't favour Claude.** In the frontier check, GPT-6.3 Astra scored best on indirect answers (.281) and Claude Opus 5.5 scored worst of the four (.334).

**Where bias could still get in.** The model chose which datasets to use, how the question is worded, which yardsticks to build and how to describe the results. Every skeptic so far has been the same model family. In the reluctant-yes set, any history the model drafts could read more naturally to models than to people.

**What changed.** Three tickets. T-107 has a model from another family, GPT or Gemini, try to refute the claims now rather than at the end. T-106 records who wrote every text in the new set, person or model, and checks whether models score better on model-written texts. T-105 lets the owner and friends write a free starter set from their own experience. The paper will disclose that a model ran the analysis and is one of the models evaluated, and a person reviews every claim before it is published.

## 11. The owner becomes the data, 18 December

**What we thought.** The reluctant-yes question needs real people's texts and ratings, which takes weeks and thousands of dollars.

**What changed.** The owner suggested becoming the data source. A local writer game shows an invented texting situation, assigns one of eight stances (happy yes, reluctant yes, irritated yes, maybe, dodge, soft no, direct no, irritated no), and the owner types the reply they would really send, then labels what it meant on agreement, willingness and annoyance. This is the writer-intent design behind iSarcasm and deISEAR. The owner's own labels are the answer key, so no model decides what a reply meant.

**Guardrails.** Replies stay in an owner-only folder outside git and are never sent anywhere until a model test the owner approves. The game answers only a page that holds a key made at startup. The 120 situations were written by Claude Opus 5.5, recorded as such on every one, and checked against Circa, CEI and CSC for copying. The model test and its four yardsticks were written into the protocol before the first reply. Three reviewers checked usability, data safety and design, and a practice round saved one reply correctly before the test data was deleted.

**How many.** A 40-reply pilot, about 20 to 25 minutes, then 240 replies, 30 per stance, for a first result. Pairs of replies to the same situation in two stances start after reply 120. More writers are needed before any general claim.

## 12. Every model on the same footing, 18 December afternoon

**What we thought.** Claude Haiku 4.5 had collapsed when the frontier check shuffled its answer orders. Either the code that undoes an order was wrong, or the fixed order had been helping small models all along. Four of the models shut down in January and the provider keys stay on the laptop being given away, so the owner approved about $20 to rerun every model now.

**What we did.** The rules went into the follow-up protocol before any request (`c7e42c4`). Every model answered the full view of all four tests in the balanced orders. The frontier models had already answered the Circa prompts in exactly these orders, so those answers were rescored rather than asked again. A 224-item subset was asked twice more, once in the fixed order and once reversed. GPT-4.1 mini and Claude Haiku 4.5 answered every emotion scenario with "speaker" changed to "listener". Once the reruns showed every fixed-order model getting worse, a rule for what counts as a lean toward a listed slot was committed (`cb7bd7f`) before that table was built, together with a check that every saved prompt matches the order stored with it.

**What we found.**
- **The fixed order flattered every fixed-order model on the Circa tests.** Shuffled minus fixed, the clear changes ran from +.117 to +.258. Gemma 4 on flipped meaning (+.045) and Claude Opus 4.5 on indirect answers (+.079) were the only Circa changes whose range reached zero. Across all four tests, the order change swapped which of two models scores better 13 times. Under gate G5, answer order is a headline measurement finding and every fixed-order table is history.
- **It is not a scoring bug.** None of the 4,400 saved shuffled Circa answers disagreed with the order stored for it, and an outside reviewer later rescored all 10,516 shuffled forecasts and got the same losses. Read as the rule was written, which counts only extra probability on a slot, just GPT-4o mini has a clear lean, toward the second and third slots, and Claude Haiku 4.5 has none. So gate G2 lands on its "no bug, no lean" branch, which sends Haiku's drop to a skeptic before any rerun is paid for. The reruns had already run under the owner's approval, and both outside reviewers in chapter 13 looked at the drop.
- **A reading the rule never stated.** When the table was built, the code also counted too little probability on a slot. Under that looser reading GPT-4.1 mini, Claude Haiku 4.5 and GPT-4o mini all put 6 to 8 points too little on the last-listed answer, a slot that held a rare answer in the fixed order. A reviewer of the paper draft caught the mismatch. The looser reading is reported as a departure from the rule, and the owner decides which reading gate G2 takes.
- **Indirect answers, shuffled.** The four frontier models scored .281 to .334 against the reply-only word counter's .441. Claude Opus 4.5 at .507 is not clearly different from the word counter. The other six, .602 to .765, are clearly worse than it.
- **Flipped meaning, shuffled.** The frontier models got both sides of 40 to 43 of 46 flips right, Claude Opus 4.5 got 24, and the rest got 3 to 18.
- **Emotions, shuffled.** Every model scored worse than both the even split (.875) and the within-type mix (.834), from DeepSeek V4.1 Flash at .887 to Gemma 4 at 1.062. The frontier models sat at .949 to 1.012, so their bold bets cost them most.
- **Sarcasm, shuffled.** Claude Opus 5.5, Claude Fable 5.2 and GPT-6.3 Astra beat the situation rate (.448) by .049 to .063 with ranges below zero. Gemini 4 Carbon, DeepSeek V4.1 Flash and Claude Opus 4.5 are not clearly different from it, and GPT-4o and GPT-4.1 mini are clearly worse. Two Claude models top this test. The answer key is human votes, so no model judged another, but the outside review is asked to look at it.
- **Speaker or listener, the biggest surprise.** The four-model listener arm was locked on 17 December at `5ee4cf4`, and its two-of-four threshold went into the tickets at `6b480ff` on 18 December at 01:31, before any listener answer existed. Today's protocol had only named the two pilot models, and it needs both of them, which fails at one of two. The outside review asks for both rules and their order of events to stay on the record. Once that mismatch was noticed, GPT-6.3 Astra and Claude Opus 5.5 ran it too, for $1.20, under the frozen rule. Changing the one word "speaker" to "listener" improved GPT-6.3 Astra from 1.010 to .757 and Claude Opus 5.5 from .937 to .804. Astra's listener score beats every yardstick on the emotion test, including readers predicting each other (.810), and its top pick matched 35 of the 43 scenarios where all three readers agreed, up from 13. GPT-4.1 mini improved by .046 (range −.064 to −.029) and Claude Haiku 4.5 by .019, whose range reaches zero. Three of four models moved clearly, so gate G6 fires. The main run asks every model both wordings, emotion is reported as a measurement-sensitivity result, and sarcasm drops its reply-only view to pay for it. The speaker answers came a day earlier, but a change of .25 is far beyond the run-to-run noise measured below.
- **What that might mean.** CEI's written instructions ask about the speaker while its example screen asks about the listener, so its readers may have judged the listener's feelings. If they did, every emotion score so far asked models a different question from the one readers answered, and "the emotion test mostly measures overconfidence" was partly a question mismatch. That is a hypothesis to test, never a reason to pick the wording that fits readers better. Ticket T-111 asks CEI's authors which person their readers judged.
- **The same-day check confirms it.** Both outside reviewers said the comparison mixed two days and the old fixed order. So a rule was committed (`ffa5c39`), and all 11 models answered the listener wording in the morning's shuffled orders, compared with their own shuffled speaker answers from that morning. The listener wording scored clearly better for 9 of 11 models, by .025 to .249, and GPT-4o and GPT-4o mini didn't move clearly. All four gate G6 models moved again, so the finding is confirmed. With the listener wording, all four frontier models clearly beat the within-type mix, by .044 to .074, the first time any model beat an emotion yardstick. Morning and afternoon still differ in time, and the scenarios, votes and models are the same ones, so this is a robustness check rather than a fresh replication. It cost $3.44.
- **Asking again and reversing the list.** On the 224-item subset, the seven fixed-order models asked the identical question again moved 0.1% to 12% of their forecast. Reversing the answer list moved 7% to 46%, and on the two Circa tests it made six of them clearly worse, by .18 to .40. The four frontier models moved only 3% to 16% when the list was reversed, and none of their scores moved by more than .03 except Claude Opus 5.5 on indirect answers, whose range reaches zero. Frontier models read past the order and small ones lean on it.
- **Claude Fable 5.2 cost less than recorded.** Anthropic lists it at $8 and $40 per million tokens, not the assumed $10 and $50. Its frontier-check cost fell from $1.51 to $1.21, and the ledgers were corrected (T-007).

**What changed.** The dashboard now leads with every model under shuffled orders, and the fixed-order scores sit below them as history. The order finding and the listener finding both move into the paper's measurement section. Tickets T-006, T-007, T-021, T-022 and T-024 close, with gate G2 on no bug and no lean as written, G5 as a headline and G6 fired. The round cost $12.89 at listed prices for every answered call. Its ledger says $13.52, because it keeps the reservation of every failed call and priced Fable at the old rate for most of the round. Both are inside its $20 stop.

## 13. Three outside reviews, 18 December afternoon

**What we did.** Two models from other families, GPT-6.3 Astra and Gemini 4 Carbon, read an anonymised brief of every claim with the model names replaced by codes, and tried to refute each one (T-107). Gemini's first try spent its whole allowance thinking and wrote nothing, so it ran again with more room. Separately, the owner had a second agent outside this session do a full read-only audit from its own copy of the repository. It reproduced all 44 shuffled model-and-test losses from the saved answers. Its review ran out of usage before it could commit, so this session saved it unchanged as [the outside review](reviews/2026-12-18-outside-review.md).

**What held.** All three agree that the saved scores are computed correctly, that the frontier models clearly beat the word counter on indirect answers, and that the fixed answer order flattered the older models.

**What they knocked down, and the corrections made.**
- **"Ties" was wrong.** Claude Opus 4.5 is not clearly different from the word counter, which is not the same as tied. Without a margin fixed beforehand, only "not clearly different" can be said.
- **Flip counts need one denominator.** Counts like 41 of 45 dropped a pair with an unusable answer. Every count is now read out of 46, with an unusable answer as a miss. The ranges in chapter 12 already hold that way.
- **"Frontier models read past the order" goes.** Their own repeat noise was never measured, and Claude Opus 5.5 moved 16% of its emotion forecast when the list was reversed.
- **"Emotion mostly measures overconfidence" goes.** Gemini rated it refuted. The listener result shows the models' emotion forecasts carry real information about each scenario once the question names the listener. The outside review split Astra's .254 gain into about .09 from less extreme forecasts and .16 from better aim.
- **Sarcasm has no winner.** Three models beat the situation reference, but their order among themselves is unresolved.
- **The position rule was misread in code.** See chapter 12. As written, Haiku has no clear lean.
- **A model reviewer's verdict is an argument to test, not evidence.** The outside review says so too.

**The finding that changes the plan.** The outside review rebuilt the selection of fresh flipped pairs from the full Circa release and found none left that share no row with the 46 already used, and at most 36 even under looser exclusions. Gate G3 asks for at least 40, so it lands on "too few". The lead question stays exploratory on public data, and confirmation moves to fresh human-rated question swaps (T-095). The review also found 100 more ordinary pairs available without reading their votes.

**Bugs the review found in the draft analysis.** The story picker could pick a favourable headline after its primary test failed. A synthetic writer record became "real" if its stub marker was deleted. The wording gate's code needed every model to pass. Those three go into ticket T-033, which finishes the analysis code that a usage limit interrupted.

**What changed.** The outside review's advice is to keep the project, trust the saved scores, and pause both the confirmatory claim and the big model run. Its plain verdict is that the order and perspective findings are the measurement story, and the paper should be narrowed around them. The tickets now carry T-111 to T-115 for its follow-ups, and the two reviewers cost $0.92.

## 14. Are the frontier models steady? 18 December evening

**What we thought.** Both model reviewers said "frontier models read past the order" was unproven without their own repeat noise, and that the order finding covered only models first run in a fixed order. The owner lifted the spending cap, so the check could run now.

**What we did.** A rule was committed first (`f2d8b4e`). GPT-6.3 Astra, Claude Opus 5.5, Gemini 4 Carbon and Claude Fable 5.2 answered the 224-item subset a second time unchanged, and the 400 Circa items once in the original fixed order. Gemini's fixed-order run stopped at item 77 when Google began refusing its key, saying a valid key or project was required. Its repeat run finished, so the refusal looks temporary, and its fixed-order part is left for the new laptop.

**What we found.**
- **The fixed order flatters frontier models too, much less.** Claude Opus 5.5 scored .051 better on indirect answers in the fixed order (range .021 to .087), which is material under gate G5's rule. GPT-6.3 Astra's changes were clear but under .02 (+.015 and +.010), and Claude Fable 5.2's were not clear (+.004 on both tests). Under the rule written first, the order effect is reported for frontier models too, as a smaller one.
- **Frontier repeat noise.** Asked the identical question again, the frontier models moved 1.3% to 7.3% of their forecast, against 0.1% to 12% for the older models at temperature 0. Their scores barely moved, except Gemini 4 Carbon, whose emotion and sarcasm scores shifted by .016 and .032.
- **Reversing the list against that noise.** In 8 of 16 model-and-test cases the reversed list moved a frontier model's forecast by more than twice its own repeat noise. Claude Fable 5.2 moved beyond it on all four tests and Claude Opus 5.5 moved 16% on emotions. Frontier models lean on order far less than older ones, but not zero.

**What changed.** T-112 is done except Gemini's fixed-order run. The paper reports one order effect across the lineup, large for older models and small but present for frontier ones. It cost $4.42.

## 15. Is it the model or the thinking? 18 December evening

**What we thought.** The frontier models ran with a little thinking and the older ones with none, so a gap between them mixes the model with its setting. Gate G8 was written to measure that, and Claude Opus 4.5, the comparison model for the lead story, retires on 22 January. The owner asked to use the models while the keys were on hand and lifted the cap.

**What we did.** A rule was committed first (`8b30f36`). Claude Opus 4.5 and Claude Haiku 4.5 answered all 300 emotion scenarios and all 200 flipped-meaning rows in the shuffled orders under two new settings, each twice. One kept thinking off with default sampling and a longer reply limit. The other switched on extended thinking with a budget of 1,024 thinking tokens. Gemini 4 Carbon also finished its fixed-order run.

**What we found.**
- **Thinking, not the model's age, carries most of the flipped-meaning gap.** With thinking on, Claude Opus 4.5 went from .423 to .228 on flipped meaning (range of the change −.279 to −.119) and from 24 to 41 of 46 flips with both sides right. That sits beside the frontier models' .156 to .209 and 40 to 43. Claude Haiku 4.5 went from .702 to .393 and from 7 to 25 flips. Both used about 500 output tokens per answer, against about 27 without thinking.
- **On emotions thinking helped Opus 4.5 and not Haiku 4.5.** Opus improved by .082 (range −.113 to −.053). Haiku's change of +.019 was not clear.
- **Default sampling and a longer limit change nothing.** Thinking off at default sampling moved neither model by more than .01 on either test.
- **Thinking adds noise.** Asked twice, Haiku with thinking moved about 25% of its forecast, against 12% without.
- **Gemini 4 Carbon in the fixed order.** Its changes were +.006 and +.014, under the .02 rule, like GPT-6.3 Astra's.
- **Gate G8 fires.** Opus 4.5 with thinking moved past .03 on both tests and Haiku 4.5 on flipped meaning. Under the rule, the lineup is reported in setting panels, gaps across panels are only described, the thinking check grows to the emotion subset (T-096), and the paper never says "generation".

**What changed.** The headline "frontier models follow flipped meanings and older ones don't" becomes "models that think follow flipped meanings far better". Story B of the lead, frontier against Claude Opus 4.5, can't be picked while settings differ (G8). The bridge cost $18.46.

## 16. Going public, and the rest of the lineup, 18 December afternoon

**What changed.** The owner chose to make the repository public, their own writer replies and the raw model answers included, under the MIT license. Before that, a scan of every commit on every branch found no keys, no link to the owner's employer and no copy of CEI's data, but it did find 19 full-text copies of other people's papers and web pages that the audit tools had saved. Those aren't ours to republish, so they were removed in `d6e27c1` first, and AGENTS.md says how to read them back from the history. The repository went public the same afternoon.

**The rest of the lineup.** The owner asked for every untested model in the draft lineup to run now and left the timing to this session. A rule was committed first (`8a0fc32`), and every result from it is labelled exploratory, collected before the freeze. Ten of the eleven models ran. GPT-6.2 Sol, GPT-6 Luna, Claude Sonnet 5.5, Claude Haiku 5.5, Gemini 4 Hydrogen, Kimi K3.1 Pro, GLM-5.4 and Muse Spark open finished all four tests and the listener wording. GLM-5.3 Flash finished everything but sarcasm, and Mistral Large 4 finished the two Circa tests. Qwen3.6 35B was skipped, since Sail serves it only as background jobs. GLM-5.3 Flash refused reasoning effort none and ran at minimal, its lowest. Claude Sonnet 5.5 often wrote its working instead of a bare list on the emotion test, which the runner's safety stop caught, so those runs were finished with the unusable answers counted, as the rule for every model says. Ollama refused too many requests at once at first, and those refused attempts are kept in `round5/attempts-archive`.

**Where it stopped.** The owner moved the old laptop's workspace to the Trash while Mistral Large 4 and GLM-5.3 Flash were still running, which stopped them, and took the public datasets with it. Every answer collected was saved to the repository first, and all 373 raw answer files were checked against GitHub. The new models are not scored yet. The handoff gives the three commands that finish the two models and score all ten on the new laptop. This round cost about $13.98 at the higher listed rates.

## Running ledger

| When (PST) | Step | Cost | Commit |
| --- | --- | ---: | --- |
| 17 Dec 21:46 | Repository created | $0 | `741ac13` |
| 17 Dec 23:34 | Pilot scored, four models | $0.81 | `629309f` |
| 17 Dec 23:55 | Emotion controls frozen | $0 | `5ee4cf4` |
| 18 Dec 00:20 | Newer models on emotion, dashboard | $1.18 | `569707c` |
| 18 Dec 00:46 | Older-model protocol fixed before running | $0 | `0d78489` |
| 18 Dec 00:58 | Frontier pass rule fixed before scoring | $0 | `fb93ad2` |
| 18 Dec 01:07 | Yardsticks, answer orders, frontier results | $3.80 | `df6fb0e` |
| 18 Dec 01:14 | Older and local model results | $3.75 | `fe56224` |
| 18 Dec 09:58 | Rules for the shuffled reruns fixed before running | $0 | `c7e42c4` |
| 18 Dec 10:05 | Position lean rule fixed before its table | $0 | `cb7bd7f` |
| 18 Dec 10:27 | Shuffled reruns, subset, order and listener checks | $12.89 | `fda5037` |
| 18 Dec 10:27 | Claude Fable 5.2 repriced to its listed $8 and $40 | −$0.30 | `fda5037` |
| 18 Dec 10:30 | GPT-6.3 Astra and Gemini 4 Carbon review the claims | $0.92 | this chapter |
| 18 Dec 10:34 | Same-day listener rule fixed before running | $0 | `ffa5c39` |
| 18 Dec 10:50 | Same-day listener check, all 11 models | $3.44 | this chapter |
| 18 Dec 10:41 | Frontier repeat and fixed-order rule fixed before running | $0 | `f2d8b4e` |
| 18 Dec 10:55 | Frontier repeat and fixed-order check | $4.42 | chapter 14 |
| 18 Dec 11:00 | Settings bridge rule fixed before running | $0 | `8b30f36` |
| 18 Dec 11:31 | Settings bridge, and Gemini's fixed-order run | $18.97 | chapter 15 |
| 18 Dec 12:16 | Copies of other people's papers removed before going public | $0 | `d6e27c1` |
| 18 Dec 12:25 | Rule for the rest of the lineup fixed before running | $0 | `8a0fc32` |
| 18 Dec 13:05 | Ten more lineup models, answers saved, not yet scored | $13.98 | chapter 16 |

Spent so far, about $63.77, priced from the token counts each run file records at listed prices, adding $13.98 for the rest of the lineup to the $49.79 below. That is the $9.15 the earlier run files hold after the Fable correction, $12.89 for the afternoon round, $0.92 for the reviewers, $3.44 for the same-day check, $4.93 for the frontier check with Gemini's fixed-order run, and $18.46 for the settings bridge. The owner lifted the $100 cap on 18 December. The ledgers, which also keep every failed call's reservation, run a little higher. The other session's own calls are not in these numbers.
