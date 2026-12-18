# Protocol version 3, draft

> **DRAFT, awaiting the owner's approval.** This is not yet protocol version 3. It becomes the frozen protocol only after a reviewer from another model family or a person has checked it (T-036), every line marked **STUB** has been filled from the source named beside it, and the owner says yes in chat (gate G14). Until then no main-run request may be sent under it, and [the follow-up protocol](followup-protocol.md) governs every run.

**STUB means a placeholder.** It stands for a value that doesn't exist yet, such as the digest of an item set nobody has built, a cap from a trial that hasn't run or a number from a check still to come. Every line holding one says STUB, and section 24 lists them all with what fills each. No STUB is a result. None may be quoted as one, and none may reach a run file, the dashboard or the paper.

**Where this comes from.** Drafted on 18 December 2026 on branch `study/circa-context`, after commit `cb7bd7f`, from [the tickets](../TICKETS.md), [the roadmap](roadmap-to-paper.md), [the paper outline](paper-outline.md), [the methods audit](methods-audit.md), [the precedent map](precedents.md) and the code it names. It writes the rules ticket T-016 asks for, fills the freeze tickets T-030 to T-037 as far as today's evidence allows, and answers five findings of the second audit, N03, N04, N12, N13 and N14. The tickets stay the plan of record until the owner approves a change, and section 25 lists every place a ticket needs a matching edit.

**Two lists share the letter N.** Second-audit findings carry two digits, such as N03. Rows of the precedent map's table of choices with no linked precedent carry one, such as precedent N4. The second audit's full write-up isn't in the repository yet (T-013), so section 22 summarises the five findings this draft answers.

**Times** are Pacific (PST). Run records keep UTC.

## What this means

- **Every model gets the same items in the same answer orders.** Each item shows one of 16 balanced orders of its answer list, the same for every model, undone before scoring.
- **Only two item sets give confirmatory results.** The fresh flips, which played no part in building the test, for following reader flips, and 100 fresh Circa pairs, for forecasting indirect answers and for whether seeing the setting helps (RQ2). Results on CEI, CSC and the discovery flips are secondary analyses of data already seen.
- **The lead number is a gain over a word counter.** It is how much more often the lineup's models follow reader flips, and hold when readers hold, than a word counter that reads the question and the reply. It averages the named models with equal weight, and the claim needs its interval above zero.
- **No winner, ever.** Each test reports four fixed verdict words against yardsticks and one anchor model, with Holm correction, plus simultaneous rank sets. The smallest gap worth reporting is fixed per test before any main-run answer exists.
- **Every unusable answer is counted, and claims have to survive the rule for them.** An unanswered row counts as the worst answer. A forecast whose numbers add to 95 is rescaled in the main score and charged as the worst answer in a check row, and a claim stands only when both agree.

## 1. Scope

**Path P only.** This protocol covers the public-data paper on Circa, CEI and CSC. The reluctant-yes set and the writer game have their own rules, in [the new-set plan](new-set-sources.md) and [the writer game](writer-game.md).

| Question | What it asks | Status in version 3 |
| --- | --- | --- |
| RQ1, the lead | When readers' reading of the same reply flips between two questions, does the model's flip too, and does it hold when readers hold? | Confirmatory on the fresh flip set if gate G3 finds enough flips. Otherwise exploratory, and confirmation moves to fresh human-rated pairs (T-095) |
| Indirect answers | Do models forecast how readers split on indirect answers better than yardsticks that barely read? | Confirmatory on the 100 fresh Circa pairs |
| RQ2 | Beyond the question, does seeing the setting improve the forecast? | Confirmatory on the fresh pairs, with no direction predicted |
| RQ3 | Are emotion and sarcasm forecasts calibrated, and do they carry signal beyond yardsticks? | Secondary analysis of data already seen. Emotion is a diagnostic and never ranks models |
| RQ4 | How much do answer order, wording, settings, thinking, repeat noise, drift and possible exposure move the answers? | Exploratory |

**What a claim is about.** Every claim names models and their call settings together, a model-plus-setting bundle (precedent P14). The paper says "these models", never "models in general" or "a generation", unless gates G8 and G16 both come back clean and the claim resamples models as well as items (G18).

**What is never claimed.** The list in [the paper outline](paper-outline.md) holds. Nothing about willingness, reluctance or irritation, no ranking on emotion, no fine ranking of the lineup, no human ceiling, no history of language models, no general emotional-intelligence score and nothing about how common flips are in real conversation.

## 2. Item sets

Each set is fixed by the SHA-256 of its row keys, each followed by a newline, in the order `study_cases.cases` returns them. That is the digest `contrast.id_digest` computes. Digests without STUB were computed on 18 December from the pinned public files, reading row keys only, and the pilot pairs, discovery challenge and smoke digests match study.toml. Appendix A holds every digest in full.

| Set | Rows | How picked | ID digest starts | Role in version 3 |
| --- | --- | --- | --- | --- |
| Fresh Circa pairs | 200 rows, 100 pairs, 10 per setting | **STUB.** A new selector extends `circa_pairs.py` to leave out every row, normalised reply and question component used by any earlier set, the fresh flips and the probes, then picks by hash without reading votes. The methods audit (M04) found the frozen selector allows at most 490 balanced pairs, so 100 fit | **STUB** | Confirmatory for indirect answers and RQ2, all three views |
| Pilot Circa pairs | 200 rows, 100 pairs | `circa_pairs.py`, the pilot selector | `5aa02d8e` | History and bridge only. The main run asks only the 25 of its pairs in the repeat-and-reversed subset. Its shuffled full-view rows from the frontier check and the round of 18 December stay exploratory |
| Discovery challenge | 200 rows, 50 screened shifts and 50 controls | `contrast.py`, version contrast-v1 | `7706da5f` | Asked in the main run, full view. RQ1 on it is exploratory, since its flips were found during discovery (precedent P5) |
| Fresh flips | **STUB** rows | The contrast-v1 screen on rows that share no row, reply or question component with any earlier set (T-008) | **STUB** | Confirmatory for RQ1 if G3 passes. If the owner picks the reuse pool instead (T-014, decision 2) it is a sensitivity set and RQ1 stays exploratory |
| CEI | 300 scenarios, 60 per subtype | Every scenario, five CSVs pinned in `study_cases.CEI_SHA` | `1671afbd` | Reused. Full view only. The emotion diagnostic |
| CSC | 256 replies from 128 writers in 45 situations | One reply per writer per relationship, by hash, pinned by `public_csc.REFERENCE_SHA256` | `f6bf6bbe` | Reused. Reply-only and full views. Sarcasm |
| Repeat-and-reversed subset | 224 rows, 25 Circa pairs, 25 challenge pairs, 60 CEI scenarios, 32 CSC writers | `order_subset.py`, version order-subset-v1 | four digests in Appendix A | Noise and order shift, never ranked (section 12) |
| Emotion subset | 140 scenarios, 28 per subtype | `emotion_design.py`, version controls-v1 | `5c9fa574` | The emotion order arms (T-025) and the thinking check's emotion arm (T-096) |
| Exposure probe items | **STUB** | The probe rules of T-017 | **STUB** | Exposure only (section 14) |
| Smoke set | 100 rows, 10 families | The pilot's development rows | `c327588a` | Format trials only, never in a version 3 table |

**What selection may read.** The fresh-pairs selector reads no votes. The fresh-flip screen reads two votes per row, and the other three score it, so selection and scoring use different readers (precedent P5). Nothing that picks items reads model output.

**After the freeze** no row is added, swapped or dropped except by a dated addendum (section 21).

## 3. Prompts

- **Full view.** Prompt version 2.0 from `forecast_task.prompt`, with only the instruction's answer list reordered by `answer_order.ordered_prompt`. Everything else is byte for byte the version the pilot and the frontier check used.
- **Reduced views.** Circa's reply-only and question-plus-reply views and CSC's reply-only view use version 2.1, which adds one sentence per reduced view saying what is hidden (T-020), if gate G9 passes. **STUB**, the version 2.1 wording and its digests until T-020 and T-027 land. If G9 fails, version 2.2 or G9's fallback applies (section 15).
- **One user message.** No system prompt, examples, tools or memory. Dataset names, row ids, votes, labels and other variants stay hidden, as in [the pilot protocol](pilot-protocol.md).
- **CEI asks about the speaker.** Listener wording joins only if G6 fires.
- **Prompt digests.** **STUB**, the digest of every distinct prompt per set and view, written by the runner's dry run (T-018) and checked by a test before the freeze.

## 4. Answer orders

- **The orders.** `answer_order.py`, version answer-order-v1. An eight-option list has 16 orders, its 8 rotations each read forward and backward. CSC's two options have 2.
- **Who sees which.** Each unit, a Circa pair, a challenge pair, a CEI scenario or a CSC writer, gets one order by a hash of its row keys, spread across the orders within its setting, subtype or screen group. Votes are never read. Both rows of a pair share the order, every view of a row shares it, and every model sees the same order for the same item.
- **Undoing.** `answer_order.decode` puts each number back on its label before anything is scored. A test round-trips all 16 orders on every eight-option task and both orders on CSC (T-006).
- **How balanced it is.** Counted on 18 December, the pilot pairs put 10 to 18 rows on each order, the challenge 12 to 14, CEI 18 to 20 and CSC 128 on each of its two. Balance within each stratum isn't perfect (second audit N33), so position analyses weight each order by its rows. **STUB**, the counts on the fresh sets.
- **What is reported.** For every model, its average probability by listed position with intervals, and the spread of its loss across the 16 orders beside its repeat noise (T-052).
- **What it can't do.** Balanced orders spread a position lean across items and undo it, they don't remove it (precedent P6). Rotations break Circa's partly ordered yes-to-no scale, which the pilot's fixed list didn't follow either.
- **Fixed-order rows** from the pilot and the older controls move to a historical appendix (G5).

## 5. Lineup and call settings

**The policy, awaiting the owner's yes (T-014, decision 1).** Two classes of settings.
- **Class A, pilot settings.** The seven models first run in the fixed order keep the pilot's settings so they stay comparable with the pilot and the drift check. Temperature 0, thinking off, a 128-token cap, a 40-second timeout.
- **Class B, lowest thinking.** Every other model runs at the lowest thinking level it accepts, with the provider's default sampling and no temperature sent.
- **Gate G8 decides the tables.** Below the settings bar, one table with a settings column. Above it, separate panels for the two classes, with gaps across panels only described (section 15).

| Model | Exact id | Route | Class | Thinking | Token cap | Timeout | Group |
| --- | --- | --- | --- | --- | ---: | ---: | --- |
| GPT-4.1 mini | `gpt-4.1-mini-2025-04-14` | OpenAI chat completions | A | Not a reasoning model | 128 | 40 s | Pilot anchor. Shuts down 14 January 2027, so runs first |
| Claude Haiku 4.5 | `claude-haiku-4-5-20251001` | Anthropic messages, API version 2023-06-01 | A | Off | 128 | 40 s | Pilot anchor, the comparison anchor and a drift model |
| DeepSeek V4.1 Flash | `deepseek-ai/DeepSeek-V4.1-Flash-1214` | Sail | A | Off, as the pilot sent it | 128 | 40 s | Pilot anchor |
| Gemma 4 31B | `gemma4:31b`, tag digest **STUB** | Ollama | A | `think` false | 128 | 40 s | Pilot anchor |
| GPT-4o mini | `gpt-4o-mini-2024-07-18` | OpenAI | A | Not a reasoning model | 128 | 40 s | Older control. Shuts down 14 January |
| GPT-4o | `gpt-4o-2024-08-06` | OpenAI | A | Not a reasoning model | 128 | 40 s | Older control. Shuts down 14 January |
| Claude Opus 4.5 | `claude-opus-4-5-20251101` | Anthropic, 2023-06-01 | A | Off | 128 | 40 s | Older control. Retires 22 January |
| GPT-6.3 Astra | `gpt-6.3-astra` | OpenAI | B | Reasoning effort low, its lowest | 4,096 | 180 s | Frontier |
| Claude Opus 5.5 | `claude-opus-5-5` | Anthropic, 2023-06-01 | B | Effort low, thinking always on | 4,096 | 180 s | Frontier |
| Gemini 4 Carbon | `gemini-4-carbon` | Google generateContent | B | thinkingLevel low, its lowest | 4,096 | 180 s | Frontier, with a $15 spend cap |
| Claude Fable 5.2 | `claude-fable-5-2` | Anthropic, 2023-06-01 | B | Effort low | 4,096 | 240 s | Frontier. In the lineup only on the owner's yes (T-014, decision 3). Price **STUB** (T-007) |
| GPT-6.2 Sol | `gpt-6.2-sol` | OpenAI | B | Effort low, since it accepts nothing lower | **STUB** | **STUB** | Current mid tier |
| GPT-6 Luna | `gpt-6-luna` | OpenAI | B | Effort none | **STUB** | **STUB** | Current small |
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | Anthropic, 2023-06-01 | B | The lowest it accepts, **STUB** from the trial | **STUB** | **STUB** | Current mid tier |
| Claude Haiku 5.5 | `claude-haiku-5-5` | Anthropic, 2023-06-01 | B | Thinking disabled | **STUB** | **STUB** | Current small |
| Gemini 4 Hydrogen | `gemini-4-hydrogen` | Google | B | thinkingLevel low | **STUB** | **STUB** | Current mid tier |
| Kimi K3.1 Pro | `moonshotai/Kimi-K3.1-Pro` | Sail Flex | B | None if accepted, otherwise low, **STUB** from the trial | **STUB** | **STUB** | Open model, with a $7 spend cap |
| Qwen3.6 35B | `Qwen/Qwen3.6-35B-A3B` | Sail Flex | B | None | **STUB** | **STUB** | Open model |
| GLM-5.4 | `glm-5.4`, tag digest **STUB** | Ollama | B | `think` false | **STUB** | **STUB** | Open flagship |
| GLM-5.3 Flash | `zai-org/GLM-5.3-Flash` | Sail | B | Its lowest level, **STUB** from the trial | **STUB** | **STUB** | Open model |
| Mistral Large 4 | `mistral-large-4`, tag digest **STUB** | Ollama | B | `think` false if offered, **STUB** from the trial | **STUB** | **STUB** | European open model |
| Muse Spark open | `muse-spark-open`, tag digest **STUB** | Ollama | B | `think` false if offered, **STUB** from the trial | **STUB** | **STUB** | Meta's open weights |

That is 22 models with Claude Fable 5.2 and 21 without. Grok has no key, Meta's closed models and Qwen's flagship can't be reached, and Gemini 4 Neon is left out on cost. The eleven models not yet run get their caps and timeouts from a 20-item trial each (T-023), with the cap raised once if the trial was cut off. Each model's spend cap is its trial projection plus 30% (**STUB** per model, T-023 and T-030).

**How each setting is enforced.**

| Setting | Where it is written | How the runner enforces it | How the analysis checks it |
| --- | --- | --- | --- |
| Exact model id | study.toml, one table per model (T-018), commit **STUB** | Refuses any model or setting not listed | Each record keeps the requested and resolved id. A resolved id outside the frozen list flags the model in table T2 |
| Route and API version | study.toml | One connector per route. Anthropic calls send version 2023-06-01, as `runners/access.py` does today | The API version is saved on every record |
| Thinking | study.toml | One request field per route, `reasoning_effort`, `output_config.effort`, `thinkingConfig.thinkingLevel` or `think` | Reasoning tokens are saved per item. A class A model that bills reasoning tokens is flagged |
| Temperature | study.toml | Sent only for class A, never with top_p on Claude, never to Gemini | Checked through the request digest |
| Token cap | study.toml, from T-023 | The provider's output-token field | The finish reason is saved, and a cut-off is a harness failure (section 11) |
| Timeout | study.toml | A client-side deadline per request | Elapsed time is saved, and a timeout is a harness failure |
| Spend | study.toml, a cap per model and test | A ledger reservation before each test, a dollar ceiling and a stop file that halts within one request (T-019) | Every paid ticket has a ledger row in [the story](research-story.md) |
| The whole request | Rebuilt from study.toml and the frozen prompt | The SHA-256 of the request body is saved on every attempt | A test rebuilds every request from study.toml and compares digests (T-035) |
| Message shape | Runner code | One user message, no system prompt, no tools, and provider storage off where offered | The dry run prints every request body with the prompt removed |

**Reusing answers collected before the freeze.** An answer collected before the freeze is reused only when its request digest matches the frozen request byte for byte, and only on the sets that aren't confirmatory, which are CEI, CSC and the discovery challenge. It keeps its collection date, and the run file says so. Nothing collected before the freeze enters a confirmatory test (G11).

**Blinding.** Model names sit behind codes in the analysis inputs until the frozen analysis has run once (T-033). **STUB**, the code list, kept privately.

## 6. Scores

**The loss.** The Brier score against each reader vote, `grade.loss`, averaged over a row's votes and then with equal weight over rows. Zero is perfect, 2 is all probability on an answer no reader chose, and an even split scores .875 on eight options and .500 on two. Lower is better. Tests are never combined (precedent P2).

**How a loss is read.** Always as a row-by-row difference from a yardstick, the anchor or another model on the same rows, never as a level alone (precedent P2).

| Question | Items | Primary quantity | Compared with | A claim needs |
| --- | --- | --- | --- | --- |
| RQ1, the lead | The confirmatory flip set | L, the lineup's average flip discrimination minus the word counter's (section 7) | The question-plus-reply word counter | L's 95% interval above zero |
| RQ1, per model | The same | Each model's flip discrimination d | No change at all, which scores 0, and the word counter | Holm-adjusted p at or below .05 |
| RQ1, the stories | The same | Group averages of d (section 15, G18) | The word counter, Claude Opus 4.5 and the older controls | L passing first, then Holm-adjusted p at or below .05 in a family of five |
| Indirect answers | Fresh Circa pairs, full view | Loss | The reply-only word counter with repeated replies removed, the usual mix in the same setting, and the anchor | Holm-adjusted p at or below .05 |
| RQ2 | Fresh Circa pairs | Full view minus question-plus-reply loss, per model | Zero, either direction | Holm-adjusted p at or below .05 |
| RQ3, emotion | CEI, full view | Raw loss, and loss softened toward the same-subtype mix | The even split for raw loss, the same-subtype mix for softened loss | Holm-adjusted p at or below .05. Never a ranking |
| RQ3, sarcasm | CSC, full view | Loss | The situation rate, the usual mix and the anchor | Holm-adjusted p at or below .05, holding under the two-way interval too |
| RQ4 | The checks of sections 12 to 15 | Paired changes | The same model on the same items | Intervals only. Exploratory |

**Secondary scores, declared now so none is picked after results (T-032).**
1. Total variation distance on every test, as LeWiDi uses.
2. The ranked probability score on Circa's yes-to-no axis. **STUB**, the axis order and where hedge labels sit on it (T-032).
3. Log loss with a floor of **STUB** (T-032), as a sensitivity row only.
4. Wasserstein distance on CSC's 1 to 6 ratings, in an appendix beside LeWiDi 2025.
5. Skill within each setting, subtype or situation against its matched yardstick, then averaged (precedent P3).
6. Each model's split into miscalibration and discrimination (precedents P2 and P10).
7. The graded flip score (section 7).
8. Softened scores. Each model is blended toward the same reference it is compared with, by one weight per model fitted on the other folds and scored on the one left out. Folds are the 5 CEI subtypes, the 10 Circa settings, and 5 groups of CSC situations picked by hash of the situation text. The fitted weight is shown for every fold (precedent P10).
9. Every score broken down by reader agreement, into unanimous, majority and split items (precedent P1).
10. Top-choice vote share with tie credit split, and on CEI the matches on the 43 unanimous scenarios beside always saying sadness.
11. The strict score that charges 2 per unusable answer, and the score on rows every eligible model answered validly (section 11).
12. The exact-label flip counts (section 7).
13. On emotion, signed leans toward anger and toward joy plus trust, and how well each model separates pleasant from unpleasant feeling (methods audit M17).

## 7. What counts as a flip, and the lead test

**Sides.** Circa's eight answers fall on three sides. The yes side holds "yes", "probably yes or sometimes yes" and "yes under some conditions". The no side holds "no" and "probably no". Neutral holds "in the middle", "unsure" and "other".

**Readers' side on a row** is the side holding more than half its held-back votes, which with three votes means at least two. Otherwise the row has no side.

**A model's side on a row.** Add the model's probability on each side. The row is neutral when the neutral total is larger than both the yes and the no totals, or when yes and no tie. Otherwise its side is whichever of yes or no holds more (precedent N3).

**Confirmed flips and stable pairs.** A pair screened as a shift is a confirmed flip when readers' held-back sides are yes on one row and no on the other. A pair screened as stable is confirmed stable when readers' held-back sides match and neither is neutral. A pair whose held-back votes contradict its screen, or leave a row with no side, is left out and counted. Keeping the screen groups apart keeps selection separate from scoring (precedent P5).

**Following and breaking.** On a confirmed flip a model follows when its side is yes on the row readers read as yes and no on the row they read as no. Flipping the wrong way doesn't count. On a confirmed stable pair a model breaks when its two sides are yes and no, in either order.

**Flip discrimination**, d = F minus S, where F is the share of confirmed flips a model follows and S the share of confirmed stable pairs it breaks (precedent N4). A model that never changes scores 0. One that changes on every pair in a random direction scores about minus .5.

**An unusable row counts against the model**, as not following on a flip and as breaking on a stable pair. Dropping every pair with an unusable row is a sensitivity row (section 11).

**The graded flip score** uses yes-side probability. On a confirmed flip, the yes-side probability on the row readers read as yes minus that on the row they read as no. On a stable pair, the absolute difference between its two rows. The score is the mean over flips minus the mean over stable pairs, from minus 1 to 1, with no change at all scoring 0. It describes the top of the lineup when the yes-or-no count reaches its ceiling (G17, precedent P4).

**Exact-label sensitivity.** The pilot's rule, both top labels matching readers' strict majority labels, with tie credit split (T-009), plus Circa's relaxed labels (methods audit M13).

**On the discovery challenge,** counted on 18 December from held-back votes alone, 48 of the 50 screened shifts are confirmed flips by sides, 2 held and are left out, and all 50 controls are confirmed stable. By exact top label the counts are 46 and 49, as in `results/references.json`. The counts by sides come from a one-off count that no committed code reproduces yet, and the code that makes them joins `references.py` before the freeze (section 24). The second audit counted 48 and 52 by sides (N13), because it put the 2 shifts that held among the stable pairs.

**An invented example.** "I have to work late" reads as no to "Coming to dinner?" and as yes to "Busy tonight?". A model leaning no on the first and yes on the second follows that flip.

**The lead test (second audit N13).**
- **Per model.** d for every eligible lineup model on the confirmatory flip set.
- **The comparator.** d for the question-plus-reply word counter, `word_counter_question_reply` in `references.py`, computed the same way on the same pairs. The version with repeated replies removed is a sensitivity row.
- **The primary number.** L is the mean of d over every eligible lineup model, each with equal weight, minus the counter's d. Its interval comes from one bootstrap that resamples flip pairs and stable pairs separately, with the same draws for every model and the counter, 10,000 draws, seed 42. The claim is that L is above zero, and it needs the 95% interval above zero. L is tested alone, outside any Holm family, as the single confirmatory claim of RQ1. It is also the gate for the story family of G18, which is tested only when L passes, so the paper's lead sentence can't come from that family when the confirmatory test has failed (section 15).
- **What L describes.** An average over these named models, picked by the lineup's rules, not over models in general.
- **Sensitivity rows.** Exact labels, the counter with repeated replies removed, and pairs with an unusable row dropped. When one disagrees with the primary on whether the interval clears zero, the abstract says the result depends on that choice. On the pilot's four models the definition alone decided it. The second audit put the pooled four minus the counter at +.272 [+.069, +.474] by sides and +.118 [-.081, +.314] by exact label, counted over all 100 pairs. It counted the 2 screened shifts that held as stable pairs, which this section leaves out, so neither figure is L as defined here. Both are quoted from the audit's own result file, which isn't in the repository yet (T-013).
- **Per model** d is tested against no change and against the counter, in one Holm family (section 9). Models are never tested against each other except through rank sets.
- **Precision target.** The expected 95% half-width of L should be no wider than the flip margin of .10 (section 10). It guides how large the flip set is, and G13's power rule, not this target, decides whether the lead is confirmatory. **STUB**, the simulated half-width for each way of growing the flip set (T-031), from which the owner picks (T-014, decision 2). On the pilot's 100 pairs the second audit found each model's interval about .31 wide and the four pooled about .24 wide.
- **Futility power.** If the lineup truly gains nothing over the counter, Story C's futility test (G18) reaches its verdict about 62% of the time at the target half-width of .10, and about 80% of the time at a half-width near .079, in a normal approximation. **STUB**, the simulated futility power at an L of zero for each way of growing the flip set (T-031), reported beside its half-width.

## 8. Yardsticks

Every model score sits beside forecasts that never use a language model, computed by `references.py` on the same rows (precedent P3, working rhythm rule 6). Values below are on the current rows from `results/references.json`, except those marked M10, which come from the methods audit and join `references.py` in T-009. **STUB**, every value on the fresh Circa pairs and fresh flips, computed before the freeze.

| Test | Yardstick | Value on current rows | What it uses that no model sees | Role |
| --- | --- | ---: | --- | --- |
| Indirect answers | Reply-only word counter, repeated replies removed | .457 | About 152,000 Circa votes per fold | Primary yardstick |
| Indirect answers | Reply-only word counter | .441 | The same | Sensitivity, and the frontier check's bar |
| Indirect answers | Question-and-reply word counter, with and without repeats | .499 and .517 | The same | Reference |
| Indirect answers | Usual mix in the same setting | .683 | Other pairs' votes in the same setting | Second comparator |
| Indirect answers | Even split, usual mix | .875, .713 | Nothing, and other pairs' votes | References |
| Indirect answers | Readers predicting each other, noise floor (M10) | .309, .248 | The row's own votes | References no model can reach |
| Flipped meaning | Question-and-reply word counter | Loss .563, 9 of 46 flips both right | Circa votes from other settings | The RQ1 comparator |
| Flipped meaning | No change at all | d of 0, 0 flips | Nothing | RQ1 comparator |
| Flipped meaning | Half yes, half no | .558 | The screen that kept only yes or no rows | Reference |
| Flipped meaning | Reply-only word counter | .546, 41 of 49 stable pairs held | Circa votes from other settings | Reference |
| Flipped meaning | Readers predicting each other, noise floor (M10) | .200, .133 | The row's own votes | References no model can reach |
| Emotion | Usual mix in the same subtype | .834 | The same three readers' votes on the other 59 scenarios | Primary yardstick, the target for softening |
| Emotion | Even split | .875 | Nothing | Raw-loss comparator |
| Emotion | Usual mix, other four subtypes' mix | .854, .867 | Other scenarios' votes | References |
| Emotion | Readers predicting each other, noise floor (M10) | .810, .676 | The row's own votes | References no model can reach |
| Sarcasm | Situation rate pulled toward the usual mix | .448 | Other writers' votes in the same situation | Primary yardstick |
| Sarcasm | Usual mix, same-situation mix, even split | .483, .462, .500 | Other replies' votes, and nothing for the even split | The usual mix is the second comparator |
| Sarcasm | Readers predicting each other, noise floor (M10) | .460, .345 | The row's own votes | References no model can reach |

**Rules.** Each model is softened toward the same reference it is compared with, never toward the even split when the comparison is with a mix (methods audit M07, precedent P10). Readers predicting each other and the noise floor are drawn as references no model can reach, never as ceilings (precedent N10). Beating the reply-only counter is needed but not enough to show a model reads context, and the flip test carries that claim (precedent P3).

## 9. Statistics

**Intervals.** Percentile bootstrap on row-by-row paired differences, 10,000 draws, seed 42, 95% (precedent P8). What is resampled follows how the items were sampled.
- **Circa pairs**, whole pairs within each of the 10 settings.
- **Flip pairs**, whole pairs within the flip and stable groups.
- **CEI**, scenarios within each of the 5 subtypes. Readers can't be resampled, since each subtype had one fixed trio, so a drop-one-reader check and the interval that treats readers as a sample, about 1.3 times wider, are sensitivity rows (methods audit M20).
- **CSC**, writers, as `grade.bootstrap` does, for the draws that feed p-values and rank sets. Since 45 situations repeat across writers, the two-way clustered interval of Cameron, Gelbach and Miller is reported beside every sarcasm comparison (methods audit M21), and a sarcasm claim stands only when that interval agrees. This departs from precedent P8's first point and from T-010, which ask for writers crossed with situations through the pigeonhole bootstrap. The methods audit (M21) found that resampling both ways at once widens intervals about 1.7 times even when situations don't matter, while gaps between models barely change, so writers carry the draws and the two-way interval is the check.
- **Settings, subtypes and screen groups are strata, never clusters,** since 5 or 10 clusters give intervals too narrow.
- **One set of draws per test.** Every model, yardstick and anchor on a test uses the same resampled units, so L, the Holm families and the rank sets rest on one joint resample. The plain bootstrap is primary, as in every earlier result, and the version that undoes its shrinkage on small strata is a sensitivity row for Circa's 10 pairs per setting.

**Holm families (second audit N12, precedent N5).** Familywise .05 within each family. Each p-value is two-sided from the shared draws, twice the smaller share of draws on either side of zero with one draw added, so the smallest possible is about .0002, which Holm can still use for families up to about 250. A model **beats** a comparator when its Holm-adjusted p is at or below .05 and its estimate favours it.

| Family | Members | Size with 22 eligible models |
| --- | --- | ---: |
| Indirect answers | Each model against the reply-only counter with repeats removed, the setting mix and the anchor | 65 |
| RQ1, per model | Each model against no change and the question-and-reply counter | 44 |
| RQ1, the stories | The five group comparisons of G18 (section 15), tested only when L passes | 5 |
| RQ2 | Each model's full-minus-question-plus-reply change against zero | 22 |
| Sarcasm | Each model against the situation rate, the usual mix and the anchor | 65 |
| Emotion | Each model raw against the even split, and softened against the same-subtype mix | 44 |
| The frontier check, restated | The 8 comparisons of 18 December, as a sensitivity (T-005, T-045) | 8 |

The anchor isn't compared with itself, which is why the families with an anchor hold 65 and not 66. The second audit's skeptic measured what family size costs. With families of 3, 54 and 216, the gap caught 80% of the time is about .099, .127 and .138 on indirect answers and .050, .064 and .070 on emotion. Families of one test sit near the middle figure.

**The anchor is Claude Haiku 4.5 at pilot settings, awaiting the owner's yes.** It ran under every protocol so far, in the pilot, as the frontier check's bridge and in the drift check. It stays callable after the January retirements, and its settings are fixed. Emotion and RQ1 have no anchor, since emotion never ranks and RQ1 compares models only with references (second audit N13).

**When gate G8 splits the classes.** The anchor runs at class A settings, so a class B model's gap to it crosses panels. Each such gap is then described with its interval and leaves its Holm family, so the indirect-answers and sarcasm families each lose one member per class B model. Comparisons with yardsticks stay in their families, since a yardstick has no settings.

**Rank sets (second audit N12, precedent P9).** On indirect answers, RQ1 discrimination and sarcasm. Never on emotion. They come from the step-down max-t method of Mogstad, Romano, Shaikh and Wilhelm. Every pairwise gap between eligible models is divided by its bootstrap standard error. On the shared draws the largest standardised deviation over the pairs still open sets a critical value, every pair past it is separated, and the test repeats on the pairs left until none is separated. A model's set runs from one plus the number of models found better to the number of eligible models minus the number found worse. The sets are simultaneous, holding together for the whole table at least 95% of the time, because reading many single-model ranges as a table overstates certainty. No chance of being best is reported. A drop-one check removes each setting, subtype, situation or CEI reader in turn and reports any set that moves (T-010). If G8 splits the classes into panels, rank sets are built within each panel.

**Code.** These methods live in the statistics module of T-010, `stats.py`, tested on simulated data with a planted gap and near-tied models before the freeze. **STUB**, its commit.

## 10. The smallest gap worth reporting

**Rule (second audit N14, precedent N9, T-031).** For each test the smallest gap is the larger of two numbers, both fixed before any main-run answer exists.
- **A fixed bar**, 10% of the distance from the even split to the noise floor on that test's rows (methods audit M04).
- **Twice the measured instability.** A model's instability on a test is the order noise of section 12, the definition the methods audit's M24 fix gave. It is the mean, over that test's subset rows, of half the squared distance between the model's first answer and its reversed answer, undone, which is the loss one answer carries from its own wobble. It is in loss units and covers run-to-run and order noise together. Being an average per row rather than a change in a mean, it doesn't grow when the subset is small. A row where either answer is unusable is left out. The test's instability is the mean of that number over models. Repeat-only noise is reported beside it. The models are every one with complete subset arms before the freeze, which is the eleven of the round of 18 December and never fewer than the five of T-022. The first answer is each model's shuffled full-view answer from that round. Second draws in the main run are reported beside every score and never move the bar.

| Test | Even split | Noise floor | Fixed bar | Twice the instability | Smallest gap |
| --- | ---: | ---: | ---: | --- | --- |
| Indirect answers | .875 | .248 on the pilot pairs, **STUB** on the fresh pairs | .063 | **STUB** (T-022). On 10 pilot Circa items the second audit found twice the median order noise at .065 | **STUB**, at least .063 |
| Flipped meaning, loss | .875 | .133 | .074 | **STUB** (T-022) | **STUB**, at least .074 |
| Emotion | .875 | .676 | .020 | **STUB** (T-022) | **STUB**, at least .020 |
| Sarcasm | .500 | .345 | .016 | **STUB** (T-022) | **STUB**, at least .016 |
| Flip discrimination, RQ1 | Not used | Not used | .10 | Not used | .10 |

The flip margin of .10 is about five of 48 flips. It has no outside source and is named as chosen for resource reasons (precedent N9), awaiting the owner's yes. RQ2's setting effect uses the indirect-answers gap, since it is a difference in the same loss.

**Four verdict words, used everywhere (second audit N24).**
- **Beats** or **trails.** Holm-adjusted p at or below .05, in the direction of the estimate.
- **Beats by a meaningful margin.** Beats, and the estimate is past the smallest gap.
- **No meaningful difference.** Two one-sided tests at .05 place the gap within plus or minus the smallest gap. That asks roughly that the 90% interval sits inside the margin. A test's equivalence tests form a Holm family of their own, with the same members as its family of difference tests, and each family holds its familywise rate at .05. No single comparison can make both kinds of mistake, but across the two families the chance of any wrong verdict can reach .10, and the paper says so.
- **Can't tell.** Anything else. "Tie", "level with" and "no better than" appear only with the third verdict.
- **One verdict per comparison.** A difference that passes Holm always reads beats or trails. When its equivalence test passes too, the sentence says it beats or trails by less than the smallest gap, never that there is no meaningful difference. No meaningful difference is written only when the equivalence test passes and the difference test doesn't.

**What the bar can and can't do, said in advance.** Any gap that passes Holm already clears the fixed bars, except narrowly on indirect answers and the challenge, so the bar mostly governs the no-meaningful-difference sentence. On emotion and sarcasm the fixed bars, .020 and .016, sit below the expected interval half-widths of about .030 and .046, so "no meaningful difference" will rarely be writable there and those results will mostly read "can't tell" (second audit N14).

**The detectable gap.** Beside each test the paper states the gap the lineup detects 80% of the time under that test's Holm family. **STUB** per test until T-031's simulation. The methods audit's .137, .069, .105 and .162 assume all 190 pairwise tests, which this protocol doesn't run, and are quoted only as an upper reference.

## 11. Unusable answers, cut-offs, slips and missing rows

One rule for each case, applied the same way by every scorer (second audit N04).

| Case | What it is | Main score | Sensitivity rows | Counted as |
| --- | --- | --- | --- | --- |
| Valid | A JSON array of nonnegative integers, the right length, adding to 100 (`forecast_task.parse`) | Scored | None | Valid |
| Arithmetic slip | The right length, nonnegative integers, a positive total other than 100 | Rescaled to add to one (precedent N2, T-009) | Charged 2 in the strict row | A slip, in the compliance rate |
| Abstention | A right-length array of zeros | Charged 2 | Dropped, in the valid-only row | An abstention |
| Refusal or other format | No parseable array, prose, code fences, decimals | Charged 2 (precedent N1) | Dropped | A refusal or format failure |
| Cut off at the cap | Finish reason length or max_tokens | Never scored. A harness failure, asked again with identical settings up to two more times | None | A cut-off |
| Timeout or transport failure | No reply, or status 0, 408, 429, 500, 502, 503, 504 or 529 | Never scored. Asked again, up to three tries in all | None | A harness failure |
| Unanswered | Still nothing scorable after its tries, or left when a run halted on budget, the stop file or a status not retried | Charged 2, and the model is marked incomplete | Dropped | Unanswered |
| Missing model file | A planned model has no record file for a test | The analysis stops and names it | None | None |
| More than one reply | Two scorable replies to one prompt | The first in time is scored, as the follow-up protocol says | None | A duplicate |

**Eligible models.** A model is eligible on a test when at least 95% of its planned rows are usable, counting valid answers and slips, and fewer than 1% are left as harness failures after their tries (G15). An ineligible model stays in the tables, flagged with its reason, and leaves that test's Holm family, rank sets and group averages. A cap raised mid-run is a settings change and needs an addendum.

**One item set for every model.** Every model is scored on every planned row of a test, so all comparisons share rows. The roadmap's rule of comparing each pair of models only on rows both answered is dropped, since it can give rankings that loop (second audit N04). The score on rows every eligible model answered validly is a sensitivity row.

**A claim stands only when the main score and the strict row agree** on its direction and on whether it passes Holm. When they disagree the paper says the claim depends on the slip rule. One unusable answer moves a model's gap by about .007 to .008 on 200 rows, so four move it by about 0.7 to 1.1 pilot standard errors (N04).

**What the version 3 scorer must do (T-033).** Treat a missing record as unanswered instead of crashing. Save the unanswered, cut-off, slip, abstention and refusal counts in every run file. Stop with an error when a planned model's file is missing, and never print a summary naming more models than it scored.

## 12. The repeat-and-reversed subset

- **Items.** The 224 rows of `order_subset.py` (section 2).
- **Who.** Every lineup model (precedent N8).
- **Arms.** The **first answer** is the model's version 3 full-view answer to the subset row in its balanced order. For the 50 rows from the pilot Circa pairs, which the main run doesn't otherwise ask, that answer is asked as part of the subset. **Repeat** asks the identical prompt again, saved to its own record file so the runner can't skip it as already done (second audit N06). **Reverse** asks the full view with the answer list reversed from its canonical order, `order_subset.arm_prompt`, undone before scoring.
- **Rows from before the freeze.** In the round of 18 December (`c7e42c4`) every model already tested, eleven in all, answered the fixed and reversed arms. For the seven fixed-order models the fixed arm repeats their pilot prompt. Those rows stay labelled as collected before the freeze, and they feed the smallest gap (section 10).
- **What is measured.** Repeat noise, half the summed squared difference between the first and repeat forecasts, averaged over rows. Order noise, the same between the first and reversed forecasts, which is the instability behind each smallest gap (section 10). The change in mean loss between arms, with an interval. All in loss units, per test.
- **How it is used.** The first answer stays the headline. The subset is never ranked.

## 13. Drift

- **Who and what.** Claude Haiku 4.5 and GPT-4.1 mini answer the 300 CEI full-view prompts in their version 3 orders at pilot settings, once before the main run's first request and once after its last, saved apart from main-run rows (T-041). GPT-4.1 mini's end point lands before 14 January 2027, or Haiku 4.5 carries the end point alone (G11).
- **The measure.** The distance between start and end forecasts, defined like repeat noise, and the paired loss change with its interval.
- **A drift flag** goes up when the distance passes the larger of twice that model's repeat noise and its order noise, both on the CEI part of the subset, or when the loss change's interval excludes zero and its estimate is past emotion's smallest gap (section 10). Both models run at temperature 0, where the methods audit measured repeat noise of .0000 for Haiku 4.5 and .0039 for GPT-4.1 mini on 10 items (M24), so twice repeat noise alone would flag any change the provider makes between identical calls. Repeat noise here rests on the 60 CEI rows of the subset.
- **What a flag does** is set by G15 (section 15).
- **What it can't do.** It catches changes to these two dated models only, which the paper says (precedent N7).

## 14. Exposure

**Dates.** A dataset's exposure date is when its files first appeared in its public GitHub history, Circa in 2020, CEI's vote files in February 2026 and CSC in 2024. **STUB**, the exact commits (T-017). Dated snapshots such as `gpt-4o-2024-08-06` count as before or after by release date, not by reported cutoff (precedent P11).

**Probes, with rules committed before any probe runs (T-017).** They run on GPT-4o mini, GPT-4o, Claude Opus 4.5, Claude Haiku 4.5, GPT-4.1 mini, GPT-6.3 Astra, Claude Opus 5.5, Gemini 4 Carbon and Claude Fable 5.2 (T-028).

| Probe | Read against | A flag needs |
| --- | --- | --- |
| Guided completion, the dataset named | The same request without the name, counted by exact match on the normalised reply | The named rate above the unnamed rate with its interval clear of zero, and above the chance rate, **STUB** (T-017) |
| A quiz picking the original reply among three paraphrases | About 30 newly written control items, whose rate is the chance rate, **STUB** | The model's rate above the control rate with its interval clear of zero |
| Asking for Circa's released label where readers split | The model's own usual label rates | A positive lean toward the released label with its interval clear of zero |
| The free CEI lean check, on the 94 scenarios where all three readers disagreed (T-042) | The model's usual probability on each label | The same, per label (methods audit M35) |
| How surprised GPT-2 and Mistral 7B are by Circa rows | Newly written text | Never a flag alone. Labelled weak |

**The contrast.** The gain of newer over older models on CEI minus the same gain on the fresh Circa pairs, full view, on softened loss, with intervals resampling each dataset's units on their own and a release-date column. Older means GPT-4o mini, GPT-4o and Claude Opus 4.5. Newer means every model released after CEI's vote files went public, **STUB** until T-017 fixes the dates. A CEI gain clearly larger means the contrast's interval sits above zero. Circa is a weak reference for an emotion task, so table T4's caption says it can't fully absorb a capability gain unless T-104 runs (precedent P11).

**Wording.** "Found evidence" or "found none", never "clean" (precedent P11). Outcomes follow G10 and G16.

## 15. Decision gates

The gates are those of [the tickets](../TICKETS.md), restated with how each changes version 3. Where this draft sharpens a gate, section 25 lists the ticket edit it needs. A rule committed earlier in [the follow-up protocol](followup-protocol.md) governs the runs it was written for.

**G1. The frontier check. Passed with outcome A on 18 December.** Under this protocol outcome A means what it tested, that each frontier model beat the reply-only word counter on indirect answers by .11 to .16, and half yes and half no on flipped meaning, on reused rows (second audit N03). It doesn't show that the public tests can rank strong models against each other, which version 3 tests separately with rank sets. Its eight comparisons are restated with Holm as a sensitivity. It reopens only under G2's bug outcome.

**G2. Haiku's collapse (T-006).** The rule was committed at `cb7bd7f`, before its table was built. A bug is any saved shuffled answer whose rebuilt prompt doesn't reproduce its fingerprint, a stored order that isn't the one `answer_order.assign` gives, or Haiku running a different runner from the frontier models. A clear position lean is any listed slot where a model's probability minus readers' share for the answer shown there averages at least .05 over the 400 items, with its interval excluding zero. Outcome awaiting the owner and a skeptic. The check's file, `results/diagnostics/2026-12-18-position-lean.json`, finds no mismatched record, so there is no bug. As committed the lean rule is signed, a slot drawing at least .05 more than readers' share, and under it 1 of 11 models has a clear lean, GPT-4o mini, while Claude Haiku 4.5 has none. The table's code also counts a lean of that size away from a slot, which gives 3 of 11 with Haiku 4.5 among them, but that reading was set after the rule was committed. Adopting it would be a departure recorded with its date, and it decides which branch below applies to Haiku.
- *A harness bug.* All paid work stops, the fix lands, the frontier check and Haiku are rescored from saved answers, and G1's rule is applied again exactly as committed.
- *No bug, a clear position lean.* The drop is a real order effect and a measurement finding, and the reruns go ahead.
- *No bug, no lean.* A skeptic sees it before any rerun is paid for. The shuffled reruns of 18 December ran before this check, with the owner's approval, and the story records that order.

**G3. Fresh flips (T-008).** Outcome **STUB**, pending.
- *Enough*, proposed as at least 40 confirmed flips with matched stable pairs sharing no row with discovery. The fresh set is RQ1's confirmatory test, and the discovery flips stay exploratory.
- *Too few.* RQ1 is exploratory everywhere, the abstract says so, and confirmation moves to fresh human-rated question-swap pairs (T-095).

**G4. The second audit (T-013).** This draft answers N03, N04, N12, N13 and N14. Every other finding still needs a verdict. A critical finding blocks the freeze until fixed and rechecked, a major one is fixed or written into Limitations with its size, and a minor one gets a ticket. A critical finding after the freeze becomes an addendum committed before the run it affects.

**G5. The order bridge (T-021).** One part is decided already. Every fixed-order table moves to a historical appendix.
- *Rule.* A material order effect is a paired change of more than .02 with its interval clear of zero.
- *Any of the six other fixed-order models passes, or the order change reverses which of two of them scores better.* Order effects become a headline measurement finding beside the lead. This is the wording committed in the tickets before the bridge ran, and the reversal leg has no interval condition.
- *None.* Order is a robustness row, with Haiku as the one large case.
- *Outcome, a headline, as the research story recorded on 18 December.* The bridge's file, `results/diagnostics/2026-12-18-order-bridge.json`, shows all six other fixed-order models past the material rule on at least one test, and the order change reverses 11 pairs among those six across the four tests. Reversals that involve Claude Haiku 4.5 aren't counted.

**G6. Listener wording on emotion (T-024, controls frozen at `5ee4cf4`).**
- *Rule.* Listener wording moves paired loss by more than .02, interval excluding zero. The two committed versions disagree on how many models that needs. The ticket, frozen at `5ee4cf4`, needs at least two of four. The follow-up protocol's round of 18 December, written for GPT-4.1 mini and Claude Haiku 4.5 alone, needs both of them. GPT-6.3 Astra and Claude Opus 5.5 then ran the check too, under the ticket's rule.
- *It fires.* The main run asks every model both wordings, emotion is reported as a result about measurement, and sarcasm drops its reply-only view to pay for it.
- *It doesn't.* Speaker wording only, with the arms in the robustness table. No wording is ever chosen for fitting readers better (precedent N6).
- *Outcome awaiting the owner's choice of rule.* The check's file, `results/diagnostics/2026-12-18-listener.json`, shows 3 of 4 models past the threshold. GPT-4.1 mini moved -.046 [-.064, -.029], GPT-6.3 Astra -.254 [-.292, -.216] and Claude Opus 5.5 -.134 [-.174, -.094], while Claude Haiku 4.5's -.019 [-.042, +.002] reaches zero. Under the ticket's rule G6 fires, as the research story recorded. Under the round's rule it doesn't, since Haiku 4.5 fails.

**G7. Emotion order (T-025).** Outcome **STUB**, pending.
- *Probability follows the listed slot.* The pile-up on the first and last emotions is order bias, the balanced orders handle it, and leans are reported after it.
- *Probability follows the label wherever it sits.* It is a lean toward that label, shown in figure F9.

**G8. The settings bridge (T-026).** No direction is predicted for thinking (precedent P14).
- *Rule.* A paired loss change of more than .03, interval excluding zero, on the 300 emotion or 200 flipped-meaning prompts, for Claude Opus 4.5 or GPT-5.4, between pilot settings and the class B policy, or between the class B policy and thinking on.
- *Above it.* The lineup is reported in panels by class, gaps across panels are only described, the thinking check grows to the emotion subset (T-096), and the paper never says "generation". Concretely, rank sets are built within each panel, class B models' gaps to the class A anchor leave their Holm families (section 9), and G18's legs S2 and S3, which set the class B frontier against class A models, become described intervals, so Stories A and B can't be picked. L and every comparison with a yardstick stand, since a yardstick has no settings, and L's value within each panel is reported beside it.
- *Below it on both models.* One table with a settings column, and the bridge's size in its caption.
- Outcome **STUB**, pending.

**G9. Reduced-view prompt (T-027).** A decline is an all-zero array, a prose answer or a forecast with at least 90% on unsure, as the methods audit counted Gemma's 65 of 100 (M26).
- *Gemma declines 10 or fewer of 100 reply-only prompts under version 2.1.* Version 2.1 is frozen.
- *More.* One more wording fix as version 2.2 before the freeze. If 2.2 also fails, reduced-view gains are reported only on rows where a model committed, with decline counts beside them, and models over the threshold leave RQ2.
- Outcome **STUB**, pending.

**G10. Circa exposure before the freeze (T-028).** Outcome **STUB**, pending.
- *Nothing flagged.* The paper says the probes found no sign of memorised Circa rows, which doesn't rule out exposure.
- *Older and newer models flagged alike.* The caveat widens, and the comparison across model ages stands.
- *Newer models flagged more.* Fresh human-rated question-swap pairs (T-095) go ahead, and the headline stays hedged until they report.

**G11. Model retirements (T-029).**
- *The freeze is approved by Friday 8 January 2027.* GPT-4.1 mini, GPT-4o, GPT-4o mini and Claude Opus 4.5 run first, and the drift check's end point lands before 14 January.
- *Approved later.* Those four run the latest committed draft of version 3 on 9 January, labelled as collected before the freeze and kept out of confirmatory tests.
- *Already switched off.* The model leaves the lineup with its reason, its earlier rows stay as history, and the drift check ends with Haiku 4.5 alone.

**G12. Budget (T-030).**
- *The recomputed total sits under the $95 stop.* Everything planned runs.
- *Over it.* The owner raises the ceiling, with a hard stop $5 below it, or the cut order in section 18 applies before the freeze.

**G13. Power for the lead (T-031).** Outcome **STUB**, pending.
- *At least 80% power for L* at the flip margin of .10, with its spread simulated from measured flip rates. RQ1's lead is confirmatory.
- *Under 80%.* The lead is described, not claimed as confirmed, and the abstract says so.
- Power for each of the five story comparisons is reported beside it, simulated on d by sides over flips and stable pairs at the gaps the frontier check and the shuffled reruns measured. Every rate comes from shuffled-order runs, since the main run uses balanced orders and fixed-order rows are never set against shuffled ones. Story C's futility power at an L of zero is reported too (section 7).

**G14. Freeze approval (T-036).**
- *The owner's yes in chat.* The main run starts.
- *Requested changes.* Version 3 goes back through review.
- *An open critical audit finding.* The freeze waits.
- *Slips past 8 January.* G11 applies.

**G15. Main-run quality and drift (T-041, T-044).**
- A model under 95% usable answers on a test is ineligible there, with its reason (section 11).
- Cut-off and timed-out replies are asked again as harness failures until fewer than 1% remain.
- A drift flag (section 13) splits that model's start and end rows. The provider's block is rerun if the budget allows, otherwise every table carries a caveat.
- Projected spend past the stop applies the cut order. Room under $80 after the last batch unlocks optional tickets in their listed order.

**G16. Exposure in the analysis (T-046).**
- *A newer model beats an older model's chance rate on a CEI probe, or meets a Circa flag rule.* That dataset is flagged for that model. Its scores stay in the tables with the flag, and no headline rests on that dataset alone.
- *A flag on Circa.* The lead can't separate reading from recall for flagged models, and confirmation moves to T-095.
- *A CEI gain clearly larger than the Circa gain.* It fits exposure and is reported that way, with the caveat from section 14.
- *No flag.* Reported as found none, which rules out only large exposure.

**G17. The ceiling on flipped meaning (T-047).** This draft reads "within their intervals of the maximum" as an explicit share. The ceiling holds when at least two frontier models have an F, the share of confirmed flips followed, of .93 or more on the confirmatory flip set. On 48 flips that is 45 followed, the count at which a percentile bootstrap interval for F first reaches 1, so the share keeps that reading without leaving it to the interval method.
- *It holds.* The test separates older and smaller models from frontier ones, not frontier models from each other. The graded flip score describes the top, and rank sets among the frontier models are reported as not separable.
- *It doesn't.* Rank sets as planned.

**G18. The lead finding (T-048).** It picks one of the sentences in section 17.
- *The groups.* The frontier models, the three older hosted controls, the four pilot anchors and the full lineup. Each group's number is its models' d averaged with equal weight.
- *The story family, five comparisons under Holm (second audit N03 asked for named legs).* S1, frontier minus the question-and-reply counter. S2, frontier minus Claude Opus 4.5. S3, frontier minus the pooled older controls. S4, older controls minus the counter. S5, pilot anchors minus the counter. Each leg also gets two one-sided tests against the flip margin of .10, Holm-adjusted in the family's equivalence family (section 10), and Story B reads S2's.
- *L first.* The family is tested only when L passes, a fixed sequence that holds the familywise rate of L and the family together at .05. When L fails no leg is tested, each is reported as an interval, and the story is C or D.
- *Story A.* L passes, and S1, S2 and S3 all read beats in the frontier's favour.
- *Story B.* L passes, S1 reads beats in the frontier's favour, and S2's verdict is no meaningful difference, its two one-sided tests placing the frontier's gap to Claude Opus 4.5 within plus or minus .10. A failed S2 that isn't shown inside the margin reads "can't tell", and the result goes to Story D. Stories A and B can't both hold, since each comparison gets one verdict (section 10).
- *Story C, the futility branch (second audit N03).* L fails, and the upper end of L's 90% interval, a one-sided test at .05, sits below the flip margin of .10. Only then does the paper say these models, on average, don't follow reader flips meaningfully beyond what simple cues give. The written next step is that T-095 goes to the owner with its cost, the exposure result is reread, and no more paid Path P runs start until the owner decides.
- *Story D, everything else.* Measurement findings lead, order effects first, and the lead is reported as it came out, including "can't tell" when no group passes and futility isn't shown.
- *If G8 fires,* S2 and S3 are described rather than tested, the family holds S1, S4 and S5, and Stories A and B can't be picked (G8).
- If G3 found too few fresh flips, every story is labelled exploratory. If G13 found the test underpowered, the chosen story is described rather than confirmed. "Generation" appears only if G8 and G16 both come back clean.

## 16. Exclusions

Nothing is ever excluded for its score.
- **Letter-scored local rows** stay in their own table and never enter a family or rank set. GPT-2 is unscored (precedent P13, T-012).
- **Fixed-order rows** go to a historical appendix (G5).
- **Rows collected before the freeze** are labelled and kept out of confirmatory tests. They are reused only as section 5 allows.
- **Ineligible models** stay in tables with their reason, outside families, rank sets and group averages (section 11).
- **Pairs whose held-back votes contradict their screen** are left out of flip scores and counted (section 7).
- **The smoke set, the 20-item trials and dry runs** never appear in a version 3 table.
- **Sarcasm-Friends** stays out without its authors' written permission (T-015, T-102).
- **Gemini 2.5 names** stay out, since Google routes them to newer models.
- **Datasets flagged for exposure** stay in the tables with the flag, and no headline rests on them alone (G16).
- **Releases** hold aggregates only, with every example invented (precedent N11).

## 17. The lead sentences, written before the run (T-034)

Each sentence below is a template. Every bracket is a **STUB** filled from the generated number file after the frozen analysis runs (T-058), and none says anything yet.

- **Story A.** STUB template. "On [n] fresh question-swap flips with matched stable pairs, [the frontier models] changed their reading when readers did and held it when readers held more often than a word counter reading the question and the reply, Claude Opus 4.5 and the older hosted controls, by [gap] in flip discrimination [95% interval]."
- **Story B.** STUB template. "On [n] fresh flips, [the frontier models] followed reader flips more often than a word counter reading the question and the reply, by [gap] [interval], and came within .10 in flip discrimination of Claude Opus 4.5, released in November 2025 [gap, 90% interval]."
- **Story C.** STUB template. "On [n] fresh flips, the lineup's average gain in flip discrimination over a word counter reading the question and the reply was below .10 [90% upper bound], so on average these models did not follow reader flips meaningfully beyond what that counter does. The pilot challenge's flip result did not replicate."
- **Story D.** STUB template. "Whether these models follow reader flips beyond a word counter [can't be told, or a short description]. The clearest findings are about measurement. [Answer order moved n models' scores by more than .02 on the same items.]"
- **Results that would count against the hypothesis.** A model that flips whenever any context appears shows a flip rate on stable pairs close to its rate on flips, and a d near zero. A model no better than the word counter has an interval for its d minus the counter's that includes zero or lies below it.
- **Rules for the wording.** With G3 too few, each sentence opens "In an exploratory test". With G13 underpowered, "followed more often" becomes "had a higher measured rate". The abstract always gives the number of flips and the model versions.

## 18. Budget and the cut order (G12, T-030)

| Item | Tickets | Plan estimate | Cap |
| --- | --- | --- | --- |
| Spent before this draft | The story's ledger | $26.40 | None |
| The round of 18 December, shuffled reruns, subset arms and listener check | Follow-up protocol at `c7e42c4` | $12.89 at listed prices for every answered call, as its run and diagnostics files record. Its ledger says $13.52, since it keeps the reservation of every failed call (the research story, 18 December) | $20 |
| Paid checks before the freeze | T-021 to T-028 | About $18 to $28 in the tickets, partly covered by the round above, **STUB** after T-030 | **STUB** per ticket |
| Main run, second draws, drift and the thinking check | T-038 to T-043 | About $39 to $49 in the tickets, **STUB** after T-030 | **STUB** per model and test |
| Optional extras | T-096 to T-104 | Up to about $21 | **STUB** per ticket |
| Hard stop | G12 | $95 cumulative of the $100 budget | $95 |

**The cut order** applies in this order before the freeze, or during the run when the projection passes the stop. Optional extras go first. Then the second draw shrinks to the anchors and the frontier models. Then Claude Fable 5.2 leaves the lineup. Then the owner decides anything else. The thinking check on flipped meaning stays, since it is the only clean test of what thinking does inside one model (T-043, precedent P14). Gemini 4 Carbon and Kimi K3.1 Pro move to the smaller set of flipped meaning, emotion and the Circa full view if their trials project past their $15 and $7 caps (T-023).

## 19. The freeze record

| Item | Ticket | Status |
| --- | --- | --- |
| This document, committed and its commit quoted in the story | T-035 | **STUB** |
| Analysis code that builds tables T1 to T6 and figures F2 to F10 from an invented run file, tested against values worked by hand, with model names hidden | T-033 | **STUB** commit |
| study.toml with every model's settings, caps and timeouts, and a runner that refuses anything else | T-018, T-019 | **STUB** commit |
| Item digests | T-035 | Seven known (section 2), the fresh pairs, fresh flips and probe items **STUB** |
| Prompt digests | T-018 | **STUB** |
| Outcomes of gates G2 to G13 | T-006 to T-031 | G5 recorded as a headline. G2 and G6 await the owner's reading of their rules (section 15). The rest **STUB**, each pending |
| A test that fails when the runner's settings or items differ from Appendix A | T-035 | **STUB** |
| A skeptic from another model family or a person has listed objections and each is answered | T-036 | Pending |
| The owner's yes, quoted in the story | T-036 | Pending |
| A timestamp outside the repository, an embargoed registration, a public hash or neither | T-037 | Awaiting the owner's choice (T-014, decision 9) |

## 20. Data already seen, and choices made after the pilot

This answers the main questions of the template for analysing data the team may already have seen (precedent P7).

**What has been seen before the freeze.**
- **Pilot Circa pairs and the discovery challenge.** Results for the four pilot models, the three older controls, the four frontier models on full view, and every yardstick. The round of 18 December adds shuffled full-view results for all eleven models before the freeze. The follow-up protocol at `cb7bd7f` already records that every fixed-order model scored worse with shuffled orders, so the direction of the order bridge (G5) was seen before this draft. The round's run and diagnostics files are committed (`af698a2`, `fda5037`, with the position check in `e82f941`), and section 15 gives what G2, G5 and G6 show.
- **CEI.** Results for the pilot four, Astra, Opus 5.5 and the three older controls, plus the audit's study of each reader trio's habits. The round of 18 December adds shuffled results and the listener wording on four models.
- **CSC.** Results for the pilot four and the three older controls, plus the situation rates. The round of 18 December adds shuffled results.
- **Fresh Circa pairs and fresh flips.** Not yet selected. No model answer exists. The flip screen will read two votes per row, and nothing else is read before the freeze.

**So** confirmatory claims rest only on the fresh sets. Everything on CEI, CSC, the pilot pairs and the discovery challenge is a secondary analysis of data already seen, and the paper says so.

**Choices made after seeing pilot or audit results**, each disclosed as such. The sides definition and neutral rule for flips, flip discrimination as the lead number, the cross-fitted softening, rescaling slips, the balanced answer orders, which yardstick is primary per test, the anchor, the smallest-gap bars and the flip margin, the Holm families, version 2.1's wording, and reading Haiku's drop as an order effect. Results on reused items that depend on them are exploratory. On the fresh items they are rules fixed before those items were asked, and the paper still says when each was chosen.

## 21. Changes that need a dated addendum

**After the freeze, each of these needs an addendum committed before the run or analysis it affects.**
- Any change to an item set, prompt, answer order, model, setting, cap, timeout, retry rule or API version.
- Adding or dropping a model. Exits under G11 or G15 are recorded with their reason and still go in the departures table.
- Any change to a score, yardstick, family, anchor, smallest gap, verdict word, resampling unit, draw count, seed, flip definition or gate rule.
- A bug fix in the runner or the analysis code that changes any number, with the rerun or rescore it sets off.
- Rerunning a provider's block after a drift flag.
- Any analysis not listed here, which is labelled exploratory wherever it appears.

**Each addendum** gives the date and time with its zone, its commit, what changed and why, whether any affected answer had been seen or scored before it, and which results it touches. It is appended under a heading "Addenda" at the end of this file and never rewrites the frozen text above it.

**These don't need one.** A typo that changes no meaning, filling a STUB before the freeze, which is part of freezing, and a figure's styling that changes no number.

**Departures table.** Empty until the first version 3 request, then one row per departure, kept even when nothing changes a result (precedent P7).

| Date and time | Addendum | What departed | Why | Seen before? | Results touched |
| --- | --- | --- | --- | --- | --- |

## 22. The five second-audit findings this draft answers

**N03, outcome A claimed more than it tested.** Its skeptic rated it minor. Passing the yardsticks shows the public tests reward something forecasts that never read the exchange lack, but doesn't show they can rank strong models against each other. The finding asked version 3 to name each gate's legs instead of "either", add a futility branch, and write outcome C's next step in advance. Section 15 restates G1 as what it tested, names the five legs of G18, adds Story C's futility test with the .10 margin and writes Story C's next step.

**N04, the rules for unusable answers disagreed and the scorer crashed on a missing row.** Its skeptic rated it minor and found the real issue was rules that disagree across documents, plus two scorers that handle an incomplete file in different ways. Section 11 gives one rule per case, charges unanswered rows the worst score, keeps one item set for every model, requires claims to survive the strict row and lists what the version 3 scorer must do.

**N12, Holm families and rank ranges were named but never defined.** Confirmed as major. Section 9 defines each family and its size, names Claude Haiku 4.5 as the anchor, builds simultaneous rank sets by the step-down max-t method from one shared resample, says they hold for the whole table, keeps emotion out of rank sets and drops the chance of being best.

**N13, the lead had no declared test or precision target.** Major. Section 7 declares L, the equal-weight lineup average of side-based, direction-checked flip discrimination minus the question-and-reply counter's, with one shared pair bootstrap and an interval above zero as the claim. Exact labels are a sensitivity row, per-model results are Holm-adjusted tests against references only, and the precision target is a half-width no wider than .10, with each growth option's half-width to be simulated before the owner picks one.

**N14, the smallest gap rested on noise measured only after the freeze.** Its skeptic rated it minor, since some noise data do arrive before the freeze, and asked for the definition, the data source and a number per test. Section 10 takes the larger of a fixed bar and twice the instability measured before the freeze on every model with complete subset arms, never fewer than the five of T-022, defines instability as the mean over models of each model's per-row order noise, which covers run-to-run and order noise together, never revises the bar with main-run data, and says in advance that on emotion and sarcasm the no-meaningful-difference sentence will rarely be writable.

## 23. Precedent citations

| Choice | Section | Precedent | Verdict in the map |
| --- | --- | --- | --- |
| Forecast how readers split | 6 | P1 | Strong |
| Brier score against each vote, read as paired differences | 6 | P2 | Strong |
| Yardsticks on the same rows, the primary one named per test | 8 | P3 | Strong |
| Same reply under two questions, flips with stable pairs | 7 | P4 | Strong |
| Screen with two votes, score with three | 2, 7 | P5 | Strong |
| 16 balanced answer orders, undone before scoring | 4 | P6 | Strong |
| Rules committed before results, timestamped outside the repo | 19, 21 | P7 | Strong |
| Paired bootstrap stratified by setting, subtype or screen group | 9 | P8 | Strong |
| Sarcasm draws by writer, with the two-way interval as a check | 9 | P8 | A departure from P8's writers crossed with situations, for the methods audit's reason in M21 |
| Simultaneous rank sets, no chance of being best | 9 | P9 | Strong |
| Softening fitted on held-out folds, raw loss primary | 6 | P10 | Strong |
| Older models as exposure controls, and probes | 14 | P11 | Some |
| Letter-scored rows kept apart | 16 | P13 | Contested |
| Models compared as model-plus-setting bundles, with a settings bridge | 5, 15 | P14 | Contested |
| A skeptic from another family, model names hidden | 5, 19 | P15 | Contested |
| Charging an unusable answer 2 | 11 | N1 | No linked precedent |
| Rescaling slips | 11 | N2 | No linked precedent |
| The neutral rule for flips | 7 | N3 | Closest is Circa's relaxed labels |
| Flip discrimination as flips followed minus stable pairs broken | 7 | N4 | Closest are CheckList and contrast sets |
| Holm correction within each test | 9 | N5 | No linked precedent, though standard |
| Wording arms reported rather than picked | 15, G6 | N6 | Closest are Kumar and colleagues 2026 and Meister and colleagues 2025 |
| Drift reruns of two dated models | 13 | N7 | No linked precedent |
| A second draw on a fixed subset | 12 | N8 | Closest is Miller 2024, on paired differences |
| The smallest gap tied to noise | 10 | N9 | Closest is Card and colleagues 2020, on power |
| The noise floor as a reference, never a ceiling | 8 | N10 | Closest is Nie and colleagues 2020 |
| Aggregates-only release | 16 | N11 | No linked precedent |

**New in this draft, with no linked precedent yet.** Claude Haiku 4.5 as the single anchor, the flip margin of .10, Story C's futility test, testing the story family only after L passes, the two-way interval as a second check on sarcasm claims, and requiring the main score and the strict row to agree. Each stays only with its stated reason, and T-011 looks for a source before the freeze.

## 24. STUB register

| STUB | Where | What fills it | Ticket |
| --- | --- | --- | --- |
| The fresh Circa pairs selector, its rows and digest | 2 | A selector extending `circa_pairs.py` that leaves out every used row, reply and question component | T-035 |
| The fresh flips, their count and digest | 2, 7 | The vote-only count of fresh screened pairs and the owner's growth choice | T-008, T-014 |
| Exposure probe items and digest | 2, 14 | The probe rules | T-017 |
| Version 2.1 wording and digests | 3 | The reduced-view prompt and its rerun | T-020, T-027 |
| Every prompt digest per set and view | 3 | The runner's dry run | T-018 |
| Answer-order counts on the fresh sets | 4 | `answer_order.assign` on the fresh rows | T-035 |
| Ollama tag digests for Gemma 4 31B, GLM-5.4, Mistral Large 4 and Muse Spark open | 5 | Reading each tag on the day of the trial | T-018 |
| Token caps, timeouts and spend caps for the eleven new models, and the thinking level for five of them | 5 | The 20-item trials | T-023, T-030 |
| Claude Fable 5.2's price | 5 | Anthropic's price or usage page | T-007 |
| study.toml commit and the blinding code list | 5, 19 | The settings file and the analysis code | T-018, T-033 |
| The ranked probability score's axis and the log-loss floor | 6 | The declared secondaries | T-032 |
| Yardstick values and noise floors on the fresh sets | 8, 10 | `references.py` on the fresh rows | T-009 |
| The statistics module's commit | 9 | `stats.py` with its tests on simulated data | T-010 |
| Twice the instability per test, and so each smallest gap | 10 | The repeat-and-reversed subset answered before the freeze, by at least the five models of T-022 | T-022, T-031 |
| The commit of the code that counts confirmed flips and stable pairs by sides | 7 | `references.py` reproducing the 48 and 50 of section 7 | T-009 |
| The detectable gap per test, L's precision and power, and the futility power at an L of zero | 7, 10, 15 | Simulation from measured shuffled-order rates | T-031 |
| Exposure dates, chance rates and the newer-model list | 14 | GitHub history and control items | T-017 |
| Every estimate and cap after the round of 18 December | 18 | Measured cost per prompt | T-030 |
| Commits of this document and the analysis code, and the settings test | 19 | The freeze | T-033, T-035 |
| Outcomes of G3 and G7 to G13 | 15 | Each gate's check | T-008 to T-031 |
| Every bracket in the lead sentences | 17 | The generated number file after the frozen analysis | T-048, T-058 |

## 25. Decisions and ticket edits this draft waits on

**The owner's decisions.** Each has a recommendation written into this draft and marked as awaiting a yes (T-014).
1. **Settings.** Recommended, the two classes in section 5, with the seven fixed-order models kept at pilot settings (T-014, decision 1).
2. **Growing the flip set.** Recommended, choose by the interval each option gives L and its futility power at an L of zero once T-031 has simulated both, not by dollars alone (T-014 decision 2, second audit N13).
3. **Claude Fable 5.2.** In the lineup or not, after its price is checked (T-014 decision 3, T-007).
4. **The timestamp.** An embargoed registration, a public hash or neither (T-014, decision 9).
5. **The freeze date.** The review days, with approval by 8 January 2027 so the retiring models run under the freeze (T-014 decision 8, G11).
6. **New, the anchor.** Recommended, Claude Haiku 4.5 at pilot settings (section 9).
7. **New, the primary counters.** Recommended, the reply-only counter with repeated replies removed for indirect answers (precedent P3), and the question-and-reply counter for flips (section 8).
8. **New, slips.** Recommended, rescale in the main score and require the strict row to agree. This settles a disagreement between T-009, which rescales, and the second audit's N04, which charged slips 2 (section 11).
9. **New, the flip margin.** Recommended, .10 in flip discrimination, used for Story C's futility test and the precision target (sections 7 and 10).
10. **New, fresh Circa pairs.** Recommended, 100 fresh pairs replace the pilot pairs in the main run, which keeps indirect answers and RQ2 confirmatory (section 2).
11. **New, gate G6's rule.** At least two of four models, as the ticket froze it at `5ee4cf4`, or both pilot models, as the follow-up protocol's round said. It decides whether G6 fires (section 15).
12. **New, gate G2's lean.** Signed, as committed, or in either direction, as the table's code counts it. It decides which branch applies to Claude Haiku 4.5, and a skeptic sees it either way (section 15).

**Ticket edits needed once approved,** which this draft doesn't make itself.
- G18 in the tickets gains the story family of five, the rule that it is tested only after L passes, Story B's condition that S2 shows no meaningful difference within .10, G8's effect on S2 and S3, Story C's futility test on L's 90% upper bound and its written next step.
- G17 gains this draft's reading of "within their intervals of the maximum", F of .93 or more.
- G6 and the follow-up protocol's round agree on how many models the rule needs, once the owner settles decision 11.
- T-031 names section 10's instability, the mean over models of each model's order noise per row, and reports the futility power at an L of zero.
- T-010's "Done when" and the precedent map's P8 record that sarcasm draws resample writers, with the two-way interval as the check (section 9).
- T-022, T-038, T-039 and T-040 say the repeat arm asks the main-run prompt again into its own record file.
- The roadmap's rule of comparing models only on rows both answered is marked dropped.
- T-032 and T-035 point here for the secondaries, families and digests.

**Code edits needed to match,** which this draft doesn't make itself.
- `stats.minimum_meaningful_difference`, its definition string and its test take section 10's instability, the mean over models of each model's per-row order noise, in place of the root mean square of changes in mean loss.
- The analysis's story picker tests the family only after L passes, gives Story B only on S2's equivalence verdict, and drops S2 and S3 from the family when G8 fires.
- The analysis keeps each test's equivalence tests in their own Holm family and gives every comparison one verdict by section 10's order.

## Appendix A. Values for the code

The test of T-035 reads this block and fails when the runner or analysis disagrees. Any value reading "STUB" is a placeholder, never a result.

```toml
status = "DRAFT awaiting the owner's approval"
document_commit = "STUB"
analysis_commit = "STUB"
settings_commit = "STUB"

[prompts]
full_view = "2.0"
reduced_view = "STUB, 2.1 if gate G9 passes"
answer_orders = "answer-order-v1"
orders_eight_options = 16
orders_two_options = 2

[statistics]
draws = 10000
seed = 42
level = 0.95
familywise_alpha = 0.05
equivalence_alpha = 0.05
rank_sets = "simultaneous step-down max-t"
chance_of_best = false
valid_floor = 0.95
harness_failure_ceiling = 0.01
transport_tries = 3
cut_off_tries = 3
anchor = "claude-haiku-4-5-20251001"

[smallest_gap]
fixed_bar_pairs = 0.063
fixed_bar_contrast = 0.074
fixed_bar_cei = 0.020
fixed_bar_csc = 0.016
flip_margin = 0.10
instability_pairs = "STUB"
instability_contrast = "STUB"
instability_cei = "STUB"
instability_csc = "STUB"

[sources]
circa_sha256 = "98454df6b716dd7ff5f83a3db298849f05414688e81c2ee21b8e5a548ed897aa"
csc_sha256 = "612f37785daf7968cfa7cb62302af51d22c2856bcce249477bd579bdfb8904d7"

[id_digests]
pairs_fresh = "STUB"
pairs_pilot = "5aa02d8ed0540240b7ce882f8040de07d09c91c2a811267c3ed777b49ce318c3"
contrast = "7706da5f6531aa114d7cabaf3af0f4c01eb3487732c8cfe06c4e13272e792afa"
flips_fresh = "STUB"
cei = "1671afbd75156515cf566df4dcf295626c9460f82c7f44904d9cefdffb2a270b"
csc = "f6bf6bbe88cc8bde716d62be3511fd4593270c67e415b6aece9bd749c530a327"
smoke = "c327588a6bf53ee8cb344df15e64261757e8dfa1c6dfb57d7187542cdc6b6b3e"
cei_subset_140 = "5c9fa5749ad6bb09d3fd3aafacade888e88add7be2f07b0be57b579d0e0449e6"
subset_pairs = "d0ef996ee715e1bdf2d084c337e8fe00b9d36eea9a3b7f43b82d53365e9c55c2"
subset_contrast = "b3f565a79fd4300e072b35611ea7668736a9c9df552b0f1d60c4da5ea70ce659"
subset_cei = "9b9944f0afbca602918382281c3750fe73650d0e815f65f0aa67875b19042658"
subset_csc = "014c6997fb4b07b48e0ca1cdb4b4dfee0a83458bad0387adbb5184bf8b84aa7e"
probe_items = "STUB"
```
