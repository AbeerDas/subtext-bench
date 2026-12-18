# Roadmap to the paper

> **Superseded as the plan of record by [the tickets](../TICKETS.md).** This roadmap predates the frontier check, which passed with outcome A on 18 December. It stays for its reasoning and budget detail.

**Plan as of 18 December 2026, after the [methods audit](methods-audit.md).** It merges the earlier planning sweep with the audit's fixes. The [paper outline](paper-outline.md) shows the claims this plan is meant to support. [The status file](../results/status.json) holds the same steps for the dashboard, and gets updated whenever a step or check changes.

## What this means

- **The paper is still on track, but every claim has to be framed against references.** A word counter that sees only the reply beats three of the four pilot models on indirect answers. A label mix that never reads the scenario beats every model on emotions. A model's score means little until it sits beside forecasts like these.
- **Emotion becomes a diagnostic, not a ranking test.** It still shows how each model leans and how much it reads beyond the label mix. It can't say which model reads emotions best.
- **Only large gaps will be reliable.** Among 15 to 20 models, two need to differ by about .07 on emotions and .14 on indirect answers before the gap is trustworthy. Results show rank ranges, not a sorted table.
- **Money is now close to the ceiling.** About $2 of the $100 is spent. The earlier plan expected about $67 in total. With the audit's checks added the expected total is about $88 to $91, plus one arm whose cost is unmeasured, against a hard stop at $95. Upper-end estimates would pass $100, so the cut order below decides what runs.
- **Older models are running now as controls.** GPT-4o mini, GPT-4o and Claude Opus 4.5 run on the unchanged pilot settings. GPT-2 and Mistral 7B Instruct run locally and are scored by letter probabilities in a separate table.

## Where the evidence stands

- **Indirect answers (Circa).** Seeing the question helped every pilot model, and every interval still excludes zero after correcting for poorly calibrated reply-only forecasts. Corrected that way, the gain shrinks by about half or more for GPT-4.1 mini, DeepSeek and Gemma. Adding the setting after the question clearly helped no model, and DeepSeek got worse by .059. Gemma's large gain came mostly from declining 65 of 100 reply-only prompts.
- **Flipped meaning.** On 46 vote-confirmed flips the pilot models got both sides right 13 to 19 times under exact labels, and 17 to 24 times when probably yes counts as yes. A forecast that never changes gets 0 flips. The reply-only word counter gets 41 of 49 stable pairs, at least as many as any model. On loss only Haiku beats the usual mix.
- **Emotion (CEI).** All six models score worse than an even split raw. The usual label mix within each subtype (.834) beats every model raw and after softening. Blended toward that same mix, each model beats it by .006 to .012, a small but real signal that is too close to rank. Models lean in opposite directions, Astra and Opus toward anger and DeepSeek, Gemma and GPT-4.1 mini toward joy plus trust.
- **Sarcasm (CSC).** Models put 23% to 38% on sarcasm where at most one of four observers heard it, and 27% to 39% on no sarcasm where most did. A forecast from the sarcasm rate other replies got in the same situation scores .448, and no model reliably beats it. Every model's forecast still tracks observers within a situation.
- **Measurement threats under every comparison.** Reversing the answer list raised every pilot model's loss by .04 to .12 on 10 items, a shift shared by all four. Four models pile probability on the first and last emotions listed. The CEI instructions say speaker while its sample screen says listener. The pilot ran at temperature 0 with thinking off, while Astra and Opus 5.5 ran at low effort with provider sampling.

## Dates that can't move

- **14 January 2027.** GPT-4.1 mini shuts down. Its repeat, reversed-order and drift checks run in the same batch as the older models, and its lineup run goes first. This date comes from the earlier sweep and should be rechecked.
- **27 December 2026, the planned freeze.** It needs the owner's yes. If it slips past 5 January, GPT-4.1 mini runs the day after the freeze and its drift check shortens.
- **4 January 2027.** The ACL 2027 review deadline is too soon to freeze, run and write honestly. The target is a preprint first.

## Budget

Costs use standard prices, with no batch discount. Each row is the sweep's or the audit's estimate, and the total is their sum.

| Step | When | Expected |
| --- | --- | ---: |
| Already spent, the pilot and then Astra and Opus on emotion | done | $1.99 |
| Step 1. Older hosted models and their repeat-and-reversed subset | now | $4.6 |
| Step 4. Checks before the freeze, without the bridge's thinking arm | 20 to 26 Dec | $14.7 |
| Step 6. Main run, second draw, drift reruns and exposure probes | 28 Dec to 10 Jan | $59 to $62 |
| Step 7. Thinking effort within one model and one format check | 4 to 15 Jan | $7.5 |
| **Expected total** | | **about $88 to $91** |

The total leaves out the bridge's thinking-on arm, whose cost is unmeasured, and the few cents of the version 2.1 rerun.

**Rules that keep it under $100.**
- **Caps come from trials.** Each model's spend cap is its trial projection plus 30%, frozen before the main run.
- **No model stops halfway through a test.** The runner reserves each test's projected cost before starting it. A test that runs past twice its projection stops and is reported as stopped.
- **Two named exceptions.** Gemini 4 Carbon (about $11.5 projected) and Kimi K3.1 Pro (about $5.4) get caps of $15 and $7. If a trial projects either above its cap, that model runs a smaller set frozen at the freeze, namely flipped meaning, emotion and Circa full view.
- **Hard stop at $95 cumulative.** Cuts go in this order. Optional extras first, then the format check, then the thinking-effort check shrinks its Gemini arm to 340 items, then the second draw drops to the anchors and the cheaper half of the lineup. The owner decides whether anything else gives way (see the decisions).

## Step 1. Older models as controls, now, about $4.6

**Goal.** Rows from mid 2024 and 2025 models under the pilot's exact settings, read as controls rather than a history of language models.

- **Hosted.** gpt-4o-mini-2024-07-18, gpt-4o-2024-08-06 and claude-opus-4-5-20251101 on prompt version 2, one message, temperature 0, thinking off, a 128-token cap and the fixed answer order, on all five task sets. Expected about $0.06, $0.94 and $2.54, with hard caps of $0.18, $3.01 and $7.32 under the runner's $15 cap. GPT-3, GPT-3.5 and the original GPT-4 can't be called. gemini-2.5-pro and gemini-2.5-flash stay out, since Google routes them to newer models.
- **Records.** The runner records the finish reason, response id and fingerprint, and a cap stop counts as a harness failure, not an invalid answer.
- **Repeat and reversed subset.** 224 items picked by hash without reading votes (60 emotion scenarios, 25 Circa pairs, 32 sarcasm writers and 25 challenge pairs), asked twice more, once unchanged and once reversed. The three older models plus GPT-4.1 mini and Haiku 4.5 answer it, about $1 in all, so each model's noise and order shift are known in score units.
- **Local letter-scored models.** GPT-2 and Mistral 7B Instruct run on this Mac through the letter-probability diagnostic. They go in their own table with letter share, order shift, mean top probability and the even-split row, never ranked with direct forecasts.
- **Exposure contrast, written before the runs.** The newer-minus-older gain on CEI minus the same gain on Circa, scored with the softened loss rather than raw loss, with paired intervals and a training-cutoff column. Equal gains don't rule out exposure, since every hosted model may have seen Circa.

The rules are in [the follow-up protocol](followup-protocol.md). Results land in the private workspace's round3 folder.

## Step 2. Free fixes to scores, references and charts, $0

**Goal.** Every chart carries its yardsticks before any older-model or lineup row is shown.

- **The same reference rows on every test**, computed on each chart's own rows.
  - Even split, usual mix, and the per-setting, per-subtype or per-situation mixes.
  - The Circa word counter, reply only and question plus reply, with and without same-reply blocking.
  - The sarcasm situation rate.
  - Never-changes, always-yes and word-counter rows beside the challenge counts.
  - The CEI subtype mix and its favourite's share.
  - The human leave-one-reader-out score and the noise floor.
  - The shuffle cost, reported scale-free.
  - Each model softened toward the same reference it is compared with.
- **Grading.** Rescale any nonnegative array of the right length with a positive total. Report sum slips, abstentions and refusals as a separate compliance rate. Use one tie rule that splits credit. Keep the strict score as a sensitivity row, and report the share of probability on unsure for each view.
- **Indirect answers.** A yes-or-no direction count and a relaxed-label score beside the strict ones, with intervals. The context gain raw, against a recalibrated reply-only forecast and against the usual mix.
- **Emotion.** Signed lean toward anger and toward joy plus trust, separation scores, unanimous matches beside always saying sadness, and intervals with readers treated as a sample. Replace "none beats the usual mix" with "most models add a small but real amount beyond the label mix", and rename the dashboard column that is really the other-four-subtypes mix.
- **Sarcasm.** Two-way clustered intervals by writer and situation, a within-situation ranking measure, and the error bars renamed "more sarcasm than observers heard" and "less than observers heard".
- **Challenge.** Labelled exploratory, with the spread of both-right counts across hash orders.
- **Sentences to correct.** No model clearly gained from the setting and DeepSeek narrowly lost. "Fewer than half" and "helped only two" depend on the label scheme. The challenge holds clear yes or no flips. Circa claims cover short repeated replies.

## Step 3. Plumbing, 18 to 22 December, $0

**Goal.** Every number the paper uses comes from one versioned results file per run, and every provider is called the same way.

- **Per-model settings in study.toml.** One committed runner reads, per model, the exact id, temperature (sent alone, never with top_p on Claude, and left out where the API refuses it), the lowest thinking level, a 4,096 to 8,192 token cap for always-thinking models, streaming or a 600-second timeout, the API version and the draw plan. It refuses anything else.
- **Records that describe themselves.** Every record saves the provider, requested and resolved model, settings without the prompt, code and protocol commits, API version, full usage with reasoning tokens, finish reason, version fields such as OpenAI's fingerprint and Gemini's model version, a prompt digest and the UTC window. A cut-off or timeout is a harness failure to rerun, never a scored invalid answer.
- **Results files.** One file per run per test, models keyed by name rather than company, written once and never overwritten. The two text-blind mixes and the two floors get separate names, and only the reachable noise floor is drawn as a floor. Every diagnostic carries its row count. A privacy check runs on every run file.
- **Runner.** One connector per route (OpenAI, Anthropic, Google, Sail including Flex, and Ollama), one answer-order module for every task, new pickers that leave out every row already used, and a budget guard with per-test reservations.
- **Gemini.** Requests send thinkingLevel and never temperature, top_p, top_k or thinkingBudget. The exact ids come from the key's own model list.

## Step 4. Checks before the freeze, 20 to 26 December, about $14.7 plus the thinking arm

**Goal.** Settle answer order, emotion perspective, settings and real thinking costs before spending the main budget.

| Experiment | What it settles | Expected |
| --- | --- | ---: |
| E1 Gemini connection check | The key works, the exact ids, the paid tier | under $0.05 |
| E2 Format and thinking trials, 20 items per new model | Valid-answer rate, real thinking tokens and caps per model, with a calibration string for billed input tokens | about $1.0 |
| E3 Astra and Opus 5.5 on the 200 challenge rows | Finishes the frozen round-two protocol | about $0.8 |
| E4 Listener wording on 4 models and speaker guidance on 2, 300 emotion scenarios | Whether perspective drives the shared miss on surprise, and whether unanimous matches rise above the 35% from always saying sadness | about $1.5 |
| E5 Emotion order arms, rotation, repeat and named keys on 140 scenarios, 6 models | Probability by listed position for the four models with the most end-of-list mass, plus GPT-4.1 mini and Haiku | about $1.9 |
| E6 Anchors rerun under the balanced orders | A self-consistent lineup table, with the fixed-order pilot kept as its own table | about $5 |
| E7 Settings bridge on Opus 4.5 and GPT-5.4, 300 emotion and 200 challenge prompts | How much settings alone move scores, at pilot settings, under the new policy and with thinking on at low effort, two repeats each | about $4.4 plus the thinking arm |
| E8 Reply-only rerun under prompt version 2.1 on the anchors | Whether naming the hidden question stops Gemma declining | a few cents per model |

E4 and the two pilot models' part of E5 follow the frozen controls in [the follow-up protocol](followup-protocol.md). Running E5 on DeepSeek, Gemma, Astra and Opus extends it, so a short addendum is committed first and those runs are labelled as an extension.

**Prompt version 2.1.** One sentence per reduced view says the question and setting are hidden. It stays apart from version 2.

**Gate.** If the listener wording moves a model's paired loss by more than .02, with its interval excluding zero, for at least two of the four models, the main run asks every model both wordings and emotion is reported as a measurement-sensitivity result. To pay for it, sarcasm drops its reply-only view. No wording is chosen for fitting readers better, since that would pick the prompt on the test votes.

## Step 5. Freeze protocol version 3, 27 December, $0

**Goal.** Every rule is written, committed and timestamped before any main-run data exists, so the main run confirms rather than searches.

**Items.**
- **Circa context.** 100 fresh same-reply pairs picked by hash and balanced across the 10 settings.
- **Flipped meaning.** The existing 50 screened flips and 50 controls, plus whatever growth the owner picks. The 46 confirmed flips were part of discovery, so results on them are exploratory and never a held-out test.
- **Emotion.** The same 300 scenarios, labelled as reused because CEI has no fresh items.
- **Sarcasm.** The 256 replies.
- **Hash-picked sets.** The 224-item repeat-and-reversed subset, the exposure probe items and the 140-scenario subset for the thinking check.

**Balanced answer order.** Each item gets one of 16 orders, 8 rotations each forward or reversed, chosen by hash and spread within subtype or setting. The order is the same for every model and view, and both rows of a pair share it. It is stored and undone before scoring. Probability by listed position is reported for every model.

**What counts as a flip.**
- Answers fall on a yes side (yes, probably yes, yes with conditions), a no side (no, probably no) or a neutral side (in the middle, unsure, other).
- A model's side on a row is whichever of yes or no holds more probability. It is neutral when the three neutral labels together hold more than either.
- A flip is a move from one side to the other between the two questions of a pair. Neutral on either row is no flip. Readers' flips use the same sides on the held-back votes. Exact top-label counts are a sensitivity check.
- A made-up example. "I have to work late" reads as no to "Coming to dinner?" and as yes to "Busy tonight?". A model that leans no on the first and yes on the second has flipped.

**Primary scores and references.**
- **Following readers, the lead.** Flip rate on confirmed flips minus flip rate on confirmed stable pairs. A model that never changes scores 0, and so does one that always changes. Printed beside it are the never-changes row and the question-plus-reply word counter. The primary estimate is pooled across models.
- **Setting effect.** Circa full context minus question plus reply under version 2.1, reported raw, against a recalibrated reply-only forecast and against the usual mix.
- **Emotion, a diagnostic.** Raw loss against the even split, softened loss against each mix it was softened toward, the subtype mix and its favourite's share, signed lean and separation scores, unanimous matches, and probability by listed position. Top-choice share and the softened score are fixed secondaries. No ranking.
- **Sarcasm.** Raw and softened loss beside the situation reference, a within-situation ranking measure, and two-way clustered intervals.

**Comparisons.**
- Each model is tested against two references and one anchor with Holm correction, never in a full set of pairwise tests.
- Results show rank ranges and each model's chance of being best, never a sorted table.
- A minimum meaningful difference is set per test, at no less than twice the typical run-to-run instability. The paper states plainly that with 15 to 20 models only gaps of about .137 on indirect answers, .069 on emotions, .105 on sarcasm and .162 on the challenge are detectable, and smaller gaps are descriptive.

**Invalid answers.** After slips are rescaled, each pair of models is compared on rows both answered validly. Each model's valid share is shown, models under 95% valid stay out of rank ranges, and the pilot's charge of 2 per invalid answer is a sensitivity column.

**Gate.** The owner reads the frozen document and approves the lineup and caps in chat.

## Step 6. Main run, 28 December to 10 January, about $59 to $62

**Goal.** Answer the research questions for 18 current models under one frozen protocol with balanced answer order.

**The main run asks each model 1,727 prompts**, if the flipped-meaning test grows by 54 fresh pairs. That is 500 Circa prompts across three views, 416 flipped-meaning rows, 300 emotion scenarios and 511 sarcasm prompts across two views, about $40.6 for 18 models. Proposed settings are below. Final values go into study.toml after the trials.

| Maker | Exact id | Route | Proposed setting | Why it's in |
| --- | --- | --- | --- | --- |
| OpenAI | gpt-6.3-astra | OpenAI | reasoning effort low, its lowest | first on LMArena, already run on emotion |
| OpenAI | gpt-6.2-sol | OpenAI | effort low, since it refuses none | OpenAI's recommended mid tier |
| OpenAI | gpt-6-luna | OpenAI | effort none | small and popular, successor anchor |
| OpenAI | gpt-4.1-mini-2025-04-14 | OpenAI | not a reasoning model | pilot anchor, runs first |
| Anthropic | claude-opus-5-5 | Anthropic | effort low, thinking always on | already run on emotion |
| Anthropic | claude-sonnet-5-5 | Anthropic | thinking between tools | mid tier |
| Anthropic | claude-haiku-5-5 | Anthropic | thinking disabled | small and current |
| Anthropic | claude-haiku-4-5-20251001 | Anthropic | thinking off, API version 2023-06-01 | pilot anchor |
| Google | gemini-4-carbon | Google | thinkingLevel low | second on LMArena |
| Google | gemini-4-hydrogen | Google | thinkingLevel low | mid tier |
| DeepSeek | deepseek-ai/DeepSeek-V4.1-Flash-1214 | Sail | reasoning effort none | most used on OpenRouter, pilot anchor |
| Moonshot | moonshotai/Kimi-K3.1-Pro | Sail Flex | none if accepted, otherwise low | popular open model |
| Alibaba | Qwen/Qwen3.6-35B-A3B | Sail Flex | none | the only reachable Qwen, mid-size |
| Zhipu | glm-5.4 | Ollama | think false, its lowest level | open flagship |
| Zhipu | zai-org/GLM-5.3-Flash | Sail | its lowest level, read from the trial | fourth most used on OpenRouter |
| Mistral | mistral-large-4 | Ollama | think false, levels read first | European open model |
| Meta | muse-spark-open | Ollama | think false, levels read first | Meta's open weights |
| Google | gemma4:31b | Ollama | think false, digest recorded | pilot anchor |

**Named gaps.** xAI Grok has no key. Meta's closed models and Qwen's flagship aren't reachable. Gemini 4 Neon is left out on cost. Claude Fable 5.2 is out unless the owner adds it.

**Alongside the main run.**
- **Second draw.** Every lineup model answers the 224-item subset once more unchanged and once reversed. Per-draw loss, the noise term and the order shift sit beside each score, and the first answer stays the headline. About $1 per frontier model, $15 to $18 in all.
- **Drift.** Haiku 4.5 and GPT-4.1 mini rerun the 300 shared emotion prompts at the start and end of the window, about $0.12 each time. This can only catch changes to those two dated models.
- **Exposure probes.** The free check for a lean toward CEI's released labels reruns on every new model, adjusted per label. The direct label question, a verbatim quiz and CSC continuation run on two pre-release and two post-release models, about $0.80 per frontier model, and only probes where pre-release models sit at their measured chance rate are kept.
- **Order of running.** GPT-4.1 mini goes first. Providers are interleaved in time, so a change on one company's servers doesn't line up with one block of results. Each finished model and test writes its own run file.

**Gate.** Spend stays on track for the $95 hard stop, or the cut order applies. Every model in the rank ranges is at least 95% valid or is left out with its reason. Drift between the start and end of the window sits within repeat noise.

## Step 7. Thinking effort and the format check, 4 to 15 January, about $7.5

- **Thinking effort within one model, about $7.1.** gpt-6-luna at low and high, claude-haiku-5-5 with thinking at low and high, and gemini-4-hydrogen at high. Each runs the 140-scenario emotion subset and the whole flipped-meaning set, compared with the same model's lowest-setting run on the same items.
- **Three ways of asking, about $0.40.** gpt-4o-mini on the 300 emotion and 200 challenge rows as an integer array, as letter log-probabilities forward and reversed, and as 20 samples per row. Distinct forecasts and the share of multiples of 5 sit beside each score.
- **Optional extras.** Scoring the 533 Circa twin rows beside their twin panels, about $1 per frontier model. Scoring the 98-pair challenge pool, about $1.50 for 15 models. Sarcasm-Friends, about $5, only with its authors' written permission before the freeze.

## Step 8. Write, review and push, 4 to 31 January, $0

- **Drafting order.** Related work, data and methods from 4 January. Results and discussion once the main run is complete.
- **Numbers.** Every number comes from run files through a generated macro file, and a test checks every number in the paper against a run file.
- **Review.** A cold read against [the writing guide](writing.md) and [the figure rules](figures.md). The owner, as the accountable author, reviews every claim, and any claim the evidence can't carry is cut.
- **Disclosure.** AI agents designed, ran and analysed the study. Claude Opus 5.5, used in the analysis, is also one of the evaluated models.
- **Checklist.** ACL's Responsible NLP checklist, the Limitations section, an anonymized review copy built from a fresh history with a neutral author and a license naming each source's terms, and the Circa license question.

**What would change the paper's story.**
- If every model's flip discrimination sits near the references, the lead claim becomes that models don't follow reader flips beyond what simple cues give. That still makes a paper.
- If newer models discriminate clearly better, the claim becomes a generational difference, qualified by the exposure results and the settings bridge.

## Decisions for the owner

1. **Should every lineup model run under one shared setting?** Recommended. Each model at the lowest thinking it allows with default sampling, values written per model into study.toml, with the settings bridge measuring what that costs. The alternative is two panels, one run exactly like the pilot and one at lowest thinking, which costs nothing extra but gives two tables that can't be compared.
2. **How should the flipped-meaning test grow?** Option one adds the 54 fresh pairs whose screening votes lean the same way, with matched stable pairs, for about 90 confirmed flips. That makes the flipped-meaning test about $9.80 across 18 models, against about $4.70 for the existing rows alone. Option two scores the audit's pool of 98 candidate pairs, 92 confirmed, about $1.50 for 15 models, with intervals clustered by reply. Option three keeps the 46 as an exploratory test. All three leave per-model results rough.
3. **What gives way if spending nears $95?** The audit's checks raise the expected total to about $88 to $91. Adding Claude Fable 5.2 (about $13) would pass the hard stop unless the thinking-effort check or the second draw shrinks, or the $100 ceiling rises.
4. **Is the Gemini key on a Google project with billing on?** With billing on, Gemini costs about $26 across the plan and Google doesn't use the prompts to improve its products. A free-tier key costs nothing, but Gemini 4 Carbon has no free tier and rate limits could stall the run.
5. **Should the runner code be committed to this private repo?** Recommended, with no keys, data or raw records and a test that proves it. A reviewer will ask exactly what was sent to each model.
6. **Where does the paper go first, and how is the PDF made?** Recommended is a PDF in the repo by the end of January, then an arXiv preprint once approved. This Mac has no LaTeX, so the PDF needs either the tectonic download, which needs the owner's OK, or an HTML print whose layout matches no venue.
7. **May the LeWiDi 2025 sarcasm split files be downloaded, and should emails to the Circa and Sarcasm-Friends authors be drafted?** The download allows an offline check of which sarcasm replies were in a public test set. The emails ask which Circa license applies and for permission to use Sarcasm-Friends.
8. **Should a fresh human-rated set be pursued later?** It is the only way to test the reluctant-yes question, at roughly $400 to $750 in rater time, and needs an ethics review. It doesn't fix ordering, settings, uncertainty or baselines.
