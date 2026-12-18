# Can a stronger model predict the split among readers?

**Exploratory follow-up, 17 Dec 2026 on the host.** The original outcomes are known. Preserve the [pilot snapshot](../results/pilot.json). We are reusing existing cases to audit a measurement, without a new test set. A better score here could reflect familiarity, provider differences, or the prompt.

## Stronger models, unchanged task

- Run the full-context version 2.0 prompt and strict integer parser unchanged on all 300 CEI scenarios. Compare to the original four and the exact equal split (loss .875). No subtype or judgments in the prompt. Separately use the same full-context prompt on all 200 [challenge rows](pilot-protocol.md) and count both-correct among the 46 confirmed reversals and 49 stable controls. Do not infer natural prevalence or combine tasks.
- Use [GPT-6.3 Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra) and [Claude Opus 5.5](https://platform.claude.com/docs/en/about-claude/pricing), standard service, low effort with provider sampling defaults, one message, no tools. Cap at 1,024 output tokens including reasoning. These settings differ from the pilot. If unavailable, try [GPT-5.4](https://developers.openai.com/api/docs/models/gpt-5.4) with reasoning disabled or Claude Sonnet 4.6 with thinking off at temperature zero. Test one prompt first. Allow retries only for failed transport, retain the first returned text including invalid answers. Keep provider parameters, token usage and failures locally. Guard spending with an additional $35 ceiling for this round within the overall allowance. Stop on access or budget errors. Do not buy credit.
- Predict one reader's categorical vote. Report mean multiclass Brier loss equally weighting scenarios. An invalid answer costs 2. Show valid-only sensitivity, top-choice vote credit split over ties, average probability assigned to the favorite, and uncertainty from resampling scenarios within each subtype with the observed panels fixed. Keep incomplete runs distinct.
- Compare model excess loss to equal probabilities on identical valid rows. Decompose into squared distance from equal probabilities minus twice the alignment with observed vote shares. Compare alignment against a shuffle within subtype. Fit a single blend toward uniform using only the other four subtypes, score on the fifth and rotate. Compare a prior from those training votes. These diagnostics were motivated by the pilot and do not establish out-of-sample generality.

## What could be wrong?

The [CEI guidelines](https://github.com/jon-chun/cei-tom-dataset-base/blob/ef39daebccc0012cef7fc6970c96fbaac7808050/paper/cei-benchmark_v2_unified.md#L1758-L1768) describe trained panels using a general American English reading and preferring the more negative emotion in a genuine tie. Our audience in version 2 was unspecified. The ordered list of eight integers also makes an alignment error possible. Freeze separate controlled comparisons before calling these variants. Keep any changed method separate from the unchanged comparison. No recruitment or private exchanges.

## Controlled checks fixed before variant runs

The [source's test screen](https://github.com/jon-chun/cei-tom-dataset-base/blob/ef39daebccc0012cef7fc6970c96fbaac7808050/paper/images/fig5_labelstudio_interface.png) and [written directions](https://github.com/jon-chun/cei-tom-dataset-base/blob/ef39daebccc0012cef7fc6970c96fbaac7808050/paper/cei-benchmark_v2_unified.md#L1684-L1768) raise a perspective question. On all 300 scenarios change just “speaker” to “listener” for GPT-4.1 mini, Haiku 4.5, Astra and Opus. Compare against each system's own unchanged speaker run on the same recorded votes. This cannot identify which instructions a person actually followed.

For the two pilot systems above, separately add the speaker guidance, including the tie rule and paraphrased emotion meanings, on 300 cases. This bundles several changes. Keep the original data fields and answer order. Test the format on 140 cases, 28 in each subtype selected by hash independent of votes. Run an exact repeat, a cyclic rotation of positions (four runs of each nonzero shift per subtype, undo before scoring), and an object with named keys. The latter accepts any key order, requires each exact label once and retains the integer and sum rules. Compare changes in probability against the original on common valid rows using half the absolute differences summed over emotions. Compare score changes with invalid responses included and as matched-valid sensitivity. Freeze the [exact prompts and selection](../emotion_design.py) before the variants. Process arms in blocks. Service drift could affect contrasts.

## Older models, fixed before their runs

**Written 18 December 2026, before any older-model request.** GPT-3, GPT-3.5 and the original GPT-4 are no longer served. The oldest callable models are `gpt-4o-mini-2024-07-18`, `gpt-4o-2024-08-06` and `claude-opus-4-5-20251101`. Do not use `gemini-2.5-pro` or `gemini-2.5-flash`, which Google routes to newer models.

- **Settings.** Exactly the pilot's. Prompt version 2, one user message, temperature 0, no thinking, a 128-token cap and the fixed answer order, on the smoke, pairs, CEI, CSC and challenge sets. Record the finish reason, response id and any provider fingerprint. A reply stopped by the token cap is reported as a harness failure, apart from invalid answers.
- **Repeat and reversed subset.** A vote-blind subset chosen by hash gets asked twice more, once unchanged and once with the answer list reversed and undone before scoring. It holds 60 emotion scenarios, 25 Circa pairs, 32 sarcasm writers and 25 challenge pairs, 224 items in all. These three models and GPT-4.1 mini and Claude Haiku 4.5 all answer it, so each model's run-to-run noise and order shift are known in score units.
- **Exposure contrast.** The CEI votes went public in February 2026, after every older model's snapshot. The contrast is the newer-minus-older gain on CEI minus the same gain on the Circa pairs, using a score that resists confidence differences, the cross-fitted softened loss, with paired intervals and a training-cutoff column. A CEI gain clearly larger than the Circa gain would fit exposure. Equal gains do not rule it out, since every model may have seen Circa, and settings differ between thinking and non-thinking models. It needs newer models on the Circa sets, which the lineup run supplies.
- **Letter-scored local models.** GPT-2 and Mistral 7B Instruct v0.2 run on this Mac through the letter-probability diagnostic in `local_probe.py`. Averaging two letter orders flattens their forecasts, which alone puts a two-option sarcasm forecast at the even split. They go in a separate table with their letter share and order shift, never ranked with direct forecasts.
- **Reading the rows.** Older models are controls, not a history of language models. Every row is read against the free reference rows, which include forecasts that never read the item.

## Frontier check, decision rule fixed before scoring

**Written 18 December 2026 while the runs were in progress and before any frontier answer was scored.** GPT-6.3 Astra, Claude Opus 5.5, Gemini 4 Carbon and Claude Fable 5.2, each at its lowest thinking setting with provider default sampling, plus Claude Haiku 4.5 at the pilot's settings as a bridge, answer the 200 Circa pair rows and the 200 challenge rows in the full view only. Each pair is shown one of 16 balanced answer orders from `answer_order.py`, undone before scoring.

- **Yardsticks.** The reply-only word counter, the usual mix in the same setting and, on the challenge, half yes and half no, all from `references.py` on the same rows.
- **Passing a yardstick.** A model passes when its loss minus the yardstick's, row by row with the pilot's unit bootstrap (10,000 draws, seed 42), has a 95% interval entirely below zero. Invalid answers count 2.
- **Outcome A, public data can separate strong readers.** At least two of the four frontier models pass the reply-only word counter on the pairs and pass half yes and half no on the challenge. Then the full lineup runs on the public tests.
- **Outcome B, it cannot.** No frontier model passes either. Then the next investment is a new human-rated set built around the original question, and the public results are written up as a measurement study.
- **Outcome C, mixed.** Anything else. Report it as it is, and decide with the owner before more spending.
- **Descriptive only.** Both-right counts on confirmed flips and stable pairs, and Haiku 4.5's shift between the fixed and shuffled orders. No winner is named among the four.

## Writer game, fixed before the first reply

**Written 18 December 2026 before the owner wrote any reply.** The owner writes replies to invented texting situations in an assigned stance and labels what each reply meant. Those self-labels are the answer key. The model test, its scores, the pair score and the four yardsticks (even split, usual mix, a fixed hedge-word list and a leave-one-situation-out word counter) are fixed in [the writer game protocol](writer-game.md), section "The planned model test", and apply unchanged to any model run on these replies. The hedge-word list does not change after replies are read. Results describe how well models read this one writer, not readers in general.

## Shuffled reruns and order checks, fixed before running

**Written 18 December 2026 before any request in this round.** The owner approved about $20 while the provider keys are still on this laptop and before GPT-4.1 mini, GPT-4o and GPT-4o mini shut down on 14 January 2027 and Claude Opus 4.5 on 22 January. The round stops at $20 of estimated spend.

- **Shuffled battery.** Every model already tested runs the full view of the Circa pairs, the challenge, CEI and CSC with the balanced answer orders from `answer_order.py`, undone before scoring, skipping any task it already ran that way. The pilot four (GPT-4.1 mini, Claude Haiku 4.5, DeepSeek V4.1 Flash, Gemma 4 31B) and the older three (GPT-4o mini, GPT-4o, Claude Opus 4.5) keep their pilot settings. The four frontier models keep the frontier check's lowest-thinking settings. This makes every model comparable to the frontier rows on order. Settings still differ between the two groups, and that difference is reported, not hidden.
- **Repeat and reversed subset.** Every model answers the 224-item subset from `order_subset.py` twice more, once in the fixed order and once reversed, each arm in its own record file. For the seven fixed-order models the fixed-order arm repeats a prompt they already answered, so it measures run-to-run noise. The reversed arm measures the order shift. Both are reported in score units with intervals. No model is ranked on this subset.
- **Speaker or listener.** GPT-4.1 mini and Claude Haiku 4.5 answer all 300 CEI scenarios with the one word "speaker" changed to "listener" (`emotion_design.py`, arm `listener`). The comparison is each model's paired loss against its own pilot speaker run, plus how often its top pick matches the 43 unanimous scenarios. A shift of .02 or more with an interval excluding zero on both models triggers the perspective gate in the tickets.
- **Scoring.** The same strict parser and Brier score as every earlier run. A reply stopped by the token cap or a timeout is a harness failure and is retried, not scored as invalid. Results are aggregate run files and diagnostics files only.

## Position lean for gate G2, fixed before the table is built

**Written 18 December 2026, after the shuffled reruns showed every fixed-order model scoring worse with shuffled orders, and before any table of probability by listed position exists.** It closes ticket T-006.

- **Bug check.** Every saved shuffled answer on Circa pairs and the flipped-meaning set, from the frontier check and the shuffled reruns, is matched to its item by fingerprint. The prompt rebuilt from that item and the order stored in the record must reproduce the fingerprint exactly, and the stored order must be the one `answer_order.assign` gives that item. Claude Haiku 4.5's frontier-check answers must come from the same runner as the frontier models. Any mismatch is a bug, and gate G2's bug branch applies.
- **Position lean.** For each model and each of the eight listed slots, the probability the model put in that slot minus the share of readers who chose the answer shown there, averaged over the 400 items of both tests. The interval is the clustered bootstrap in `grade.py`. An unusable answer is left out of the average and given the average in the bootstrap, so it moves neither. A model has a clear position lean when any slot's average excess is at least .05 and its interval excludes zero.
- **Outcomes.** As written in gate G2. The shuffled reruns were run before this check under the owner's approval, because four of the models shut down in January and the provider keys stay on this laptop. The story records that order of events.

## Same-day listener check across the lineup, fixed before running

**Written 18 December 2026 before any request in this check.** Gate G6 fired on a comparison of listener answers with speaker answers from a day earlier, both in the old fixed answer order. Both outside reviewers (T-107) named that as the weak point. This check removes the day and the order from the comparison.

- **Run.** All 11 models answer all 300 emotion scenarios with "speaker" changed to "listener", in exactly the balanced shuffled order each scenario had in the morning's shuffled reruns, at the same call settings. The speaker side is those morning answers, from the same day.
- **Comparison.** Each model's listener score minus its speaker score on the same scenarios, with the clustered interval, and each wording's gap to the within-type mix (.834) with its interval. Unusable answers count 2, as everywhere.
- **Reading.** The G6 finding is confirmed when at least two of the four G6 models again move by more than .02 with an interval excluding zero in the same direction. Whatever the result, no wording is chosen because it fits readers better. Both wordings go into the main run, as G6 already requires.
- **Budget.** It stops at the round's $20 ledger.

## Frontier repeat noise and fixed order, fixed before running (T-112)

**Written 18 December 2026 before any request in this check.** Both model reviewers said the frontier models can't be called robust to answer order without their own repeat noise, and the order finding so far covers only models first run in a fixed order. The owner lifted the $100 cap on 18 December, so the round's stop rises from $20 to $40.

- **Run.** GPT-6.3 Astra, Claude Opus 5.5, Gemini 4 Carbon and Claude Fable 5.2, at the frontier check's settings, answer the 224-item subset a second time in the fixed order, identical to their first fixed-order subset answers and saved to their own files. They also answer all 400 Circa items, indirect answers and flipped meaning, once in the original fixed order.
- **Repeat noise.** How much each forecast moves between the two identical asks, as half the summed absolute change in probability, and the change in mean loss with its clustered interval.
- **Fixed order.** Each model's fixed-order score minus its shuffled score from the frontier check, on the same items, with the clustered interval. Gate G5's rule applies unchanged. A change of more than .02 with its interval clear of zero is material.
- **Reading.** If any frontier model has a material fixed-minus-shuffled change, the order effect is reported for frontier models too. If none does, the paper says it was not detected for them on Circa, never that they are immune. A reversed-list shift is compared with the same model's repeat noise, and a shift inside twice the repeat noise is not called an order effect.

## Settings bridge for the retiring Claude models, fixed before running (T-026, gate G8)

**Written 18 December 2026 before any request in this bridge.** Claude Opus 4.5 retires on 22 January 2027 and is the comparison model for the lead story, so its settings bridge runs now while the provider keys are on hand. Claude Haiku 4.5, the planned anchor, runs the same arms. GPT-5.4, which T-026 also names, waits for the new laptop.

- **Arms.** *Pilot*, thinking off, temperature 0, 128 output tokens, which is the shuffled rerun of 18 December. *Policy*, thinking off, provider default sampling, up to 4,096 output tokens. *Thinking*, extended thinking on with a budget of 1,024 thinking tokens, provider default sampling, up to 4,096 output tokens.
- **Items.** All 300 emotion scenarios with the speaker wording and all 200 flipped-meaning rows, in the balanced shuffled orders of 18 December, so each arm pairs row by row with the pilot arm. The policy and thinking arms each run twice, the second draw in its own file.
- **Rule, gate G8 as the tickets wrote it.** A paired loss change from the pilot arm of more than .03 on either test, with the interval excluding zero, on either model, puts the lineup in setting panels. Below it on both models, one table with a settings column. Each arm's repeat noise is reported from its two draws, and the thinking arm's tokens and cost are recorded.
- **Also in this run.** Gemini 4 Carbon finishes its fixed-order Circa run under the frontier rule above, after Google refused its key at item 77.
- **Budget.** The owner lifted the cap. The round's stop rises to $100 as a guard against a runaway loop.

## The rest of the planned lineup, before the freeze, fixed before running

**Written 18 December 2026 before any request in this round.** The owner asked for every untested model in the draft version 3 lineup to run now, while the keys are on hand, and left the timing to this session. These runs come before the freeze, so every result from them is labelled exploratory and collected before the freeze, and none of them can confirm the lead question. The confirmatory run still follows the frozen protocol on fresh items.

- **Models and settings, from the draft protocol's lineup, section 5.** GPT-6.2 Sol at reasoning effort low, the lowest it accepts. GPT-6 Luna at reasoning effort none. Claude Sonnet 5.5 at effort low. Claude Haiku 5.5 with thinking disabled. Gemini 4 Hydrogen at thinking level low. Kimi K3.1 Pro, Qwen3.6 35B and GLM-5.3 Flash on Sail with reasoning effort none. GLM-5.4, Mistral Large 4 and Muse Spark open on Ollama with thinking off. All at their provider's default sampling with up to 4,096 output tokens, as the draft's class B sets. A model that refuses its setting in the two-prompt trial moves to the next lowest it accepts, recorded in the story.
- **Items.** The full view of all four tests in the balanced shuffled orders of 18 December, and all 300 emotion scenarios a second time with the listener wording, since gate G6 fired and asks every model both wordings.
- **Scoring.** As for every earlier round, beside the same yardsticks with clustered intervals. The new models appear in the shuffled run files with the group "current lineup".
- **Prices.** Where providers or price lists disagree, the higher listed rate is used, so the ledger never undercounts. The provider's bill is final.
- **Budget.** The owner lifted the cap. The round's stop rises to $200 as a guard against a runaway loop.
