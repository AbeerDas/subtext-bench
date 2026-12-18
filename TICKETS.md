# Tickets to the paper

**Where we are, 18 December 2026, evening.** Every model has now run with shuffled answer orders. The fixed order had flattered all seven older models (G5, a headline). Changing "speaker" to "listener" in the emotion question improved 9 of 11 models on the same day, and with it the four frontier models beat the emotion yardstick for the first time (G6, fired and confirmed). The outside review found no fresh flipped pairs left in Circa, so G3 lands on too few and the lead question stays exploratory on public data. Its advice is to keep the project, trust the saved scores, narrow the paper to the order and perspective findings, and pause the confirmatory claim and the big model run until the draft analysis is fixed (T-033) and the protocol is frozen. The settings bridge then showed that thinking, not the model's age, carries most of the flipped-meaning gap, so gate G8 fires and results are reported by setting. Ten more lineup models then answered before the freeze, eight completely, and wait to be scored on the new laptop. About $63.77 is spent, priced at listed rates, and the owner lifted the $100 cap on 18 December. Next steps are in the [handoff](docs/handoff.md).

*Earlier, 18 December morning.* The frontier check passed with outcome A, so the public tests go ahead to a full model lineup, but Claude Haiku 4.5 fell apart once answer orders were shuffled, so every model first run in a fixed order needs a shuffled rerun before it sits beside the new ones. About $9.54 of the $100 budget is spent, and the dashboard comes first.

This file is the plan of record. Ticket ids stay fixed from today. A cut ticket keeps its id and says why it was cut. The [research story](docs/research-story.md) holds what happened so far, the [precedent map](docs/precedents.md) holds the prior work behind each method choice, and the [status file](results/status.json) feeds the dashboard.

**Statuses.** **Done** is finished. **Now** is being worked. **Next** can start as soon as what it waits on is done. **Blocked** waits on the owner or an outside answer. **Later** comes after the freeze or another later step. **Optional** runs only if its trigger fires or the budget allows.

**Paths.** **P** is the public-data paper. **H** is the new human-rated set for the reluctant-yes question, planned as a second paper. **Both** serves both.

## Paths and pivots

Two paths run from here. Path P is the paper on Circa, CEI and CSC that outcome A opened. Path H builds a new set from consented messages to test the owner's original question, whether a model hears reluctance in "oh i can do it i guess". It has its own consent, ethics and budget steps, and it is planned as a second paper from the start, since a review board alone can take weeks.

Each gate below has a rule written before its result, and says what each outcome sets off.

### Gates in Path P

**G1. Frontier check, T-005. Passed with outcome A on 18 December.**
- *Rule.* Committed at `fb93ad2` before any frontier answer was scored. A model passes a yardstick when its loss minus the yardstick's, row by row, has a 95% interval entirely below zero. Outcome A needed at least two of four frontier models to pass the reply-only word counter on indirect answers and half yes, half no on flipped meaning.
- *Result.* All four passed. GPT-6.3 Astra, Gemini 4 Carbon, Claude Fable 5.2 and Claude Opus 5.5 beat the word counter by .107 to .161, and got 40 to 43 of 45 or 46 flipped pairs both right.
- *A, taken.* The full lineup runs on the public tests.
- *B, not taken.* No model passing would have put the money into a new human-rated set first and made the public paper a measurement study.
- *C, not taken.* Anything else would have gone to the owner.
- *Reopens only if* G2 finds a bug in undoing the answer order and the rescored check no longer passes under the same rule.

**G2. Haiku's collapse, T-006. Read on 18 December, branch awaiting the owner.** No bug in 4,400 records. Read as the rule at `cb7bd7f` was written, which counts only extra probability on a slot, Haiku has no clear lean, which is the "no bug, no lean" branch. A looser reading counting too little probability, chosen only when the table was built, finds Haiku under-weighting the last slot by about 6 points. The owner picks the reading (protocol version 3, decision 12). The reruns had already run, and three outside reviews have looked at the drop.
- *Rule, fixed before looking.* A bug means a saved Haiku prompt doesn't match the order stored for it, or Haiku ran a different code path from the frontier models. A position lean means Haiku's probability by listed position passes a threshold written in T-006 before the table is built.
- *Bug.* All paid work stops. The fix lands, the frontier check and Haiku are rescored from saved answers with no new calls, and G1's rule is applied again exactly as committed.
- *No bug, clear position lean.* The drop is a real order effect, a measurement finding, and the reruns go ahead.
- *No bug, no lean.* The drop is unexplained and goes to a skeptic before any rerun is paid for.

**G3. Fresh flips, T-008 then T-014. Too few, found by the outside review on 18 December.** No unused confirmed flips remain under the original exclusions, and at most 36 under looser ones. The lead question stays exploratory on public data, and confirmation moves to T-095.
- *Rule.* Enough means at least 40 confirmed flips with matched stable pairs that share no row with the 46 used in discovery. That number is a proposal for the owner.
- *Enough.* The fresh set becomes the confirmatory test of the lead question, and the 46 stay exploratory.
- *Too few.* The abstract itself calls the lead question exploratory, and the confirmatory test moves to fresh human-rated question-swap pairs (T-095). It doesn't move to the reluctant-yes set, which holds a reply fixed under different histories and never changes the question.

**G4. The second audit, T-013.**
- A critical finding blocks the freeze until it is fixed and a skeptic rechecks it.
- A major finding is fixed before the freeze or written into Limitations with its measured size.
- A minor finding is logged with a ticket.
- If the audit hasn't finished by the freeze, the freeze goes ahead, and a later critical finding becomes an amendment committed before the run it affects.

**G5. Order bridge, T-021. Headline, 18 December.** All 14 Circa changes worsened under shuffling and 12 were material, from +.117 to +.258, in `results/diagnostics/2026-12-18-order-bridge.json`.
- *Decided now, not a gate.* Every fixed-order table moves to a historical appendix. Haiku's fixed-minus-shuffled change of +.155 on indirect answers already passes any threshold, so a gate on it would have a known answer.
- *Rule, written in T-016 before the bridge runs.* A material order effect is a paired change of more than .02 with its interval clear of zero.
- *Any of the six other fixed-order models passes, or the order change reverses which of two of them scores better.* The size of the order effect becomes a headline measurement finding beside the lead.
- *None does.* Order is a robustness row, with Haiku as the one large case.

**G6. Listener wording on emotions, T-024. Arms locked at `5ee4cf4`, two-of-four threshold added at `6b480ff`. Fired on 18 December and confirmed the same day.** Three of four models moved clearly with a day between wordings, and all four did on the same day in shuffled orders. The follow-up protocol's round rule, both pilot models, fails at one of two, so both histories stay on the record.
- *Listener wording moves paired loss by more than .02, interval excluding zero, for at least two of four models.* The main run asks every model both wordings, emotion is reported as a measurement-sensitivity result, and sarcasm drops its reply-only view to pay for it.
- *Otherwise.* Speaker wording only, and the arms go in the robustness table.
- No wording is ever chosen because it fits readers better.

**G7. Emotion order, T-025 and the main run.**
- *Probability follows the listed slot.* The pile-up on the first and last emotions is order bias. Balanced orders fix it, and emotion leans are reported after the fix.
- *Probability follows the label wherever it sits.* It is a lean toward that label, shown in the leans figure.

**G8. Settings bridge, T-026. Fired on 18 December.** Thinking on moved Claude Opus 4.5 by −.082 on emotions and −.195 on flipped meaning, and Claude Haiku 4.5 by −.309 on flipped meaning, all with intervals clear of zero, in `results/diagnostics/2026-12-18-settings-bridge.json`. GPT-5.4's arms wait for the new laptop.
- *Rule, written in T-016 before the bridge runs.* Proposed as a paired loss change of more than .03 on either test, interval excluding zero.
- *Above it on either model.* The lineup is reported in setting panels, gaps across panels are only described, the thinking check grows to the emotion subset (T-096), and the paper never says "generation".
- *Below it on both.* One table with a settings column, and the bridge's size in its caption.

**G9. Reduced-view prompt, T-027.**
- *Gemma declines 10 or fewer of 100 reply-only prompts under version 2.1.* Version 2.1 is frozen.
- *More.* One more wording fix as version 2.2 before the freeze. If 2.2 still fails, reduced-view gains are reported only on rows where a model committed, with decline counts beside them, and models over the threshold leave the setting-effect question.

**G10. Circa exposure before the freeze, T-028. Rule in T-017.**
- *Nothing flagged.* The paper says these probes found no sign of memorised Circa rows, which doesn't rule out exposure.
- *Older and newer models flagged alike.* The caveat widens, and the comparison across model ages stands.
- *Newer models flagged more.* Fresh human-rated question-swap pairs (T-095) go ahead, and the headline stays hedged until they report.

**G11. Model retirements, T-029.**
- *Freeze approved by Friday 8 January.* GPT-4.1 mini, GPT-4o, GPT-4o mini and Claude Opus 4.5 run first in the main run, and the drift check's end point lands before 14 January.
- *Approved later.* Those four run the latest committed draft of version 3 on 9 January, labelled as collected before the freeze and kept out of confirmatory tests.
- *Already switched off.* The model leaves the lineup with its reason, its earlier rows stay as history, and the drift check ends with Haiku 4.5 alone.

**G12. Budget, T-030.**
- *Recomputed total under the $95 stop.* Everything planned runs.
- *Over it.* The owner either raises the ceiling, with a hard stop $5 below it, or the cut order applies before the freeze. Optional extras go first, then the second draw shrinks to the anchors and frontier models, then Claude Fable 5.2 leaves the lineup, then the owner decides anything else. The thinking check on the flipped-meaning set stays, since it is the only clean test of what thinking does inside one model.

**G13. Power for the lead question, T-031.**
- *At least 80% power for the lead comparison.* The lead result is confirmatory.
- *Under 80%.* The lead result is described, not claimed as confirmed, and the abstract says so.

**G14. Freeze approval, T-036.**
- *The owner's yes in chat.* The main run starts.
- *Requested changes.* Version 3 goes back through review.
- *An open critical audit finding.* The freeze waits.
- *Slips past 8 January.* G11 applies.

**G15. Main-run quality and drift, T-041 and T-044.**
- A model under 95% valid answers stays out of the rank ranges, with its reason.
- Cut-off and timed-out replies are rerun as harness failures until fewer than 1% remain.
- Drift beyond repeat noise splits that model's start and end rows. The provider's block is rerun if the budget allows, or carries a caveat in every table.
- Projected spend past the stop applies the cut order. Room under $80 after the last batch unlocks optional tickets in their listed order.

**G16. Exposure in the analysis, T-046.**
- *A newer model beats an older model's chance rate on a CEI probe, or meets the Circa rule from T-017.* That dataset is flagged for that model. Its scores stay in the tables with the flag, and no headline rests on that dataset alone.
- *A flag on Circa.* The lead question can't separate reading from recall for the flagged models, and confirmation moves to T-095.
- *A CEI gain clearly larger than the Circa gain in the older-against-newer contrast.* It fits exposure and is reported that way, with the caveat that Circa can't fully absorb a capability gain unless T-104 runs.
- *No flag.* Reported as found none, which rules out only large exposure.

**G17. Ceiling on flipped meaning, T-047.**
- *The leading models' flip scores sit within their intervals of the maximum.* The test separates older and smaller models from frontier ones, not frontier models from each other, and the graded flip score describes the top.
- *They spread out.* Rank ranges as planned.

**G18. The lead finding, T-048, picking one of the sentences written in T-034.**
- *Rule.* The lead number is flip discrimination, the flip rate on confirmed flips minus the flip rate on stable pairs, pooled within each named group, with a 95% clustered interval. A group "beats" a reference when its interval sits clear of zero. The named groups are the four frontier models, the three older hosted controls, the pilot anchors and the full lineup.
- *Story B, checked first.* The frontier group beats the question-plus-reply word counter, but its gap to Claude Opus 4.5 has an interval that includes zero or favours Opus 4.5. The paper leads with following readers tracking how strong these models are rather than when they came out.
- *Story A.* The frontier group beats the word counter, Claude Opus 4.5 and the pooled older controls. The paper leads with these frontier models following reader flips that these older ones miss.
- *Story C.* No named group beats the word counter. The paper leads with these models not following reader flips beyond what simple cues give. The 46-flip result is reported as not replicated, the exposure result is reread and T-095 is proposed.
- *Story D, everything else.* Measurement findings lead, order effects first, and the lead question is reported as it came out.
- Every story is worded about these named models. "Generation" appears only if G8 and G16 both come back clean, and a claim about a group in general resamples models as well as items. If G13 found the test underpowered, the chosen story is described rather than confirmed.

**G19. Release, T-065, T-066, T-069 and T-071.**
- The owner approves or cuts every claim. An outside reader reads the draft if one can be found by T-065's deadline. Otherwise the preprint goes ahead on the owner's review alone.
- *The tectonic download approved.* The PDF uses the ACL template. *Not approved.* The paper is written as HTML and printed to PDF, which matches no venue's template.
- *The owner's arXiv account can already post to cs.CL.* Nothing more. *It needs an endorsement.* The owner asks a past cs.CL author by 10 January. Failing that, the PDF goes in the repo and the preprint waits.
- The owner decided on 18 December to make the whole repository public, as T-069 records.

### Gates in Path H

**H1. Go and ceiling, T-075.** A go with a ceiling starts T-076 onward. "Not now" keeps the source search on file, and the Path P paper names the reluctant-yes question as open.

**H2. Source route, T-076.**
- *Route 1, an existing consented corpus* such as MaiChat, with enough request-and-reply exchanges and terms that allow paid readers and sending text to model providers.
- *Route 2, a new donation* of people's own sent replies to requests, with donor consent and de-identification.
- *Route 3, elicited replies* from the [new-set plan](docs/new-set-sources.md)'s Prolific writing task or pairs exercise, labelled elicited rather than natural. It needs the owner's explicit yes, since he asked for real messages.
- *None acceptable.* Path H pauses.

**H3. Ethics, T-077 and T-080.** A university collaborator's board is free but slower. An external board's exempt review costs about $500 to $1,315 on the fee schedules found, so it needs a written quote. With no board available, Path H pauses, since nobody is recruited before review. Approval starts collection. Requested changes go back to T-078. A refusal ends Path H in its current form and the owner decides whether to redesign.

**H4. Naturalness, T-083.** A history most checkers call implausible is rewritten once or dropped with its family. If more families fail than the protocol allows, the writing approach changes before the practice round.

**H5. Practice round, T-084.** If readers can't tell willingness from agreement, the questions are reworded and piloted again. If histories barely move readers, they are strengthened before the main round, since a model can't be asked to follow a shift readers don't make.

**H6. Did readers move, T-088.** If readers' reluctance shifts between histories with the interval clear of zero and item shares are as reliable as preregistered, the models run. If the shifts are absent, the study reports that readers didn't hear the histories differently and ranks no model. If willingness and agreement can't be told apart, they are reported as one judgment.

**H7. Timing, T-091.** Path H is the second paper. It joins this one only if its analysis has passed the skeptic before the owner reviews the Path P draft (T-065), which isn't expected. Until then the Path P paper names the question as open and promises nothing that isn't under way.

### What the paper becomes

- **Path P runs cleanly with no flag on Circa.** A lineup and measurement study whose lead is following reader flips, reported as rank ranges with the story G18 picks.
- **The order bridge shows large effects beyond Haiku.** The order finding moves into the headline beside the lead.
- **Circa is flagged, or the fresh flips fall short.** Claims about frontier models on Circa are limited to what recall can't explain, and the fresh human-rated question-swap pairs (T-095) become the decisive test.
- **Settings matter.** Models are compared within setting panels, never as a story about release dates.
- **Path H.** The reluctant-yes result is its own paper. The first one names the question as open.

## Budget

### Path P, model calls

| Item | Tickets | Estimate |
| --- | --- | ---: |
| Spent so far | ledger in the story | $9.54 |
| Paid checks before the freeze | T-021 to T-028 | about $18 to $28 |
| Main run, second draws, drift and the thinking check | T-038 to T-043 | about $39 to $49 |
| **Planned total** | | **about $66 to $86** |
| Optional extras, only if room | T-096 to T-104 | up to about $21 more |

These estimates use the measured cost per prompt wherever a model has already run. The roadmap's older estimates would put the total above $100, and they look too high. Gemini 4 Carbon cost $0.25 per 200 prompts in the frontier check, about $2.2 for a full 1,727-prompt suite against $11.5 estimated, and the four pilot models' complete suites cost $0.81 together. Claude Fable 5.2's figures rest on a price assumed equal to Fable 5.1's until T-007 checks it. T-030 replaces every row with numbers from the trials, and the owner is asked for a higher ceiling only if that total passes the $95 stop.

### Path H, people and model calls

The [new-set plan](docs/new-set-sources.md) prices the full build at about $4,100 with an academic Prolific account or $4,400 without. That covers writing seed replies and histories, checking them, a pilot, main ratings from 15 readers per version, human next texts, a blind review of next texts and about $100 of model calls. An external review board adds $500 to $1,315 if no university collaborator can review. The audit's earlier $400 to $750 covered main ratings only. A leaner set of 100 families with 10 readers per version cuts main ratings to about $720, at the cost of much wider uncertainty per family. Fresh question-swap pairs (T-095), if triggered, add about $100 to $200 of rater pay and about $2 of model calls. None of this comes from the $100 model budget, and all of it is the owner's call.

## Dates that can't move

- **4 January 2027.** The ACL 2027 review deadline, too soon to freeze, run and write honestly. A preprint comes first.
- **8 January 2027.** The last day to approve the freeze with the retiring models running under it (G11).
- **14 January 2027.** GPT-4.1 mini, GPT-4o and GPT-4o mini shut down, per the second audit. T-029 rechecks this on OpenAI's deprecations page.
- **22 January 2027.** Claude Opus 4.5 retires, per the second audit.
- **End of January 2027.** The aim for a reviewed PDF in the repo.

## Tickets by phase

| Phase | What happens | Tickets | Model spend | Target |
| --- | --- | --- | ---: | --- |
| 0 | Dashboard first, and the plan of record | T-001 to T-005 | $0 | by 19 Dec |
| 1 | Free checks that can change what gets paid for | T-006 to T-013 | $0 | by 22 Dec |
| 2 | Owner decisions in one sitting | T-014, T-015 | $0 | by 22 Dec |
| 3 | Rules before runs, and the runner | T-016 to T-020 | $0 | by 23 Dec |
| 4 | Paid checks before the freeze | T-021 to T-029 | about $18 to $28 | 21 to 26 Dec |
| 5 | The freeze | T-030 to T-037 | $0 | Mon 28 Dec, or the first day the owner confirms |
| 6 | Main run | T-038 to T-044 | about $39 to $49 | from the freeze to about 8 Jan |
| 7 | Analysis and its gates | T-045 to T-054 | $0 | to about 13 Jan |
| 8 | Figures and writing | T-055 to T-065 | $0 | related work now, owner review by about 25 Jan |
| 9 | Release | T-066 to T-073 | $0 | PDF in the repo by end of Jan |
| H | Reluctant-yes set, the second paper | T-074 to T-094 | see Path H | about 12 weeks from a board's approval |
| X | Triggered and optional | T-095 to T-104 | up to about $21 | when triggered or the budget allows |

### Phase 0. Dashboard first, and the plan of record

#### T-001 Finish the dashboard and get it in front of the owner
**Now** · Path both · Waits on nothing · Free

**Why.** The owner asked for the dashboard first and wants to open it himself. Today it runs only as a local server from a terminal. Its verdict line says public data "can tell strong readers of subtext from weak ones", which claims more than was measured. That rests on 46 flips used in discovery and 200 reused rows, the order and exposure checks are still open, and a pairs test that finds no failure doesn't show the skill exists (precedent P4).

**Done when.**
- The hero and verdict lines say what was measured, such as "all four frontier models beat the yardsticks on these 200 rows under shuffled answer orders", with a plain note that the order check (T-006) and the exposure check (T-028) are still open. "Subtext" is dropped from claims.
- Every fixed-order group carries a note that it can't be compared with shuffled rows until T-021 lands, and the frontier flip counts are labelled exploratory.
- The page shows its build date and the newest run file's name at the top.
- A skeptic has checked every sentence against the run files, starting with the verdict line, and every example on the page is invented and checked by exact and near match against Circa, CEI and CSC.
- test_dashboard passes, and the page holds only aggregates and invented examples.
- One offline file built from the committed results opens with a double click. A private hosted link is made only after the owner says yes. The owner confirms he opened it himself.

#### T-002 Commit the work this plan rests on
**Now** · Path both · Waits on T-001 · Free

**Why.** The [methods audit](docs/methods-audit.md), the [roadmap](docs/roadmap-to-paper.md) and the [paper outline](docs/paper-outline.md) aren't in git, and CONTEXT.md, dashboard.html and test_dashboard.py have uncommitted changes. The freeze and the precedent map have to cite committed text.

**Done when.** Those six files, this file, the [precedent map](docs/precedents.md) and the refreshed source index are committed after the tests pass and a read of the staged file list, and pushed to `study/circa-context`.

#### T-003 Keep the tickets, the status file and the dashboard in step
**Next** · Path both · Waits on T-001 · Free

**Why.** The dashboard's roadmap reads the status file, so a second copy of the plan drifts unless they change together. CONTEXT.md still says the older models are running. An offline copy of the dashboard goes stale silently after the next run.

**Done when.** The status file's roadmap, checks and decisions carry these ticket ids, statuses and costs. The dashboard shows each gate's rule and its outcome once decided. A test fails if this file and the status file disagree on any id or status. The journal workflow rebuilds the offline dashboard at every checkpoint. CONTEXT.md's next steps point here.

#### T-004 Save Mistral 7B's emotion and sarcasm letter scores
**Done** · Path P · Commit `1dfc7a1` · Free

**Outcome.** The letter-scored run files hold Mistral 7B Instruct's 300 emotion and 256 sarcasm rows with its letter share and order shift, in the separate letter table.

#### T-005 Frontier check
**Done, outcome A** · Path P · Commits `fb93ad2` and `df6fb0e` · $3.80 spent

**Outcome.** See G1. The runs began four minutes before the rule was committed, and no answer was scored until after it, so the paper says the rule was committed before scoring and never calls it preregistered (precedent P7). The paper restates its eight comparisons with a Holm correction as a sensitivity check (T-045).

### Phase 1. Free checks that can change what gets paid for

#### T-006 Rule out a harness error behind Haiku's collapse
**Done, 18 December** · Path P · Commit `cb7bd7f` for the rule · Free · Gate G2

**Outcome.** No bug, and the lean depends on how the rule is read, as G2 records. The table is `results/diagnostics/2026-12-18-position-lean.json`.

**Why.** When only the answer order changed, Haiku 4.5 went from .516 to .671 on indirect answers and from 15 to 7 flipped pairs. The second audit already ran a fake model that always gives the true reader split through the shuffled scoring and got the reader-panel scores back, and the frontier models score well on the same shuffled rows, so a wrong undo in scoring is mostly ruled out. What hasn't been checked is whether the order shown in each saved Haiku prompt matches the order used to undo it.

**Done when.** The threshold for a position lean is written down first. Each saved Haiku prompt rebuilt from its stored order matches its saved digest, and Haiku is confirmed to have run the same code path as the frontier models. A test round-trips all 16 orders for every eight-option task and both orders for sarcasm. Haiku's and each frontier model's probability by listed position sit in one table. The verdict and its evidence are in the story.

#### T-007 Check Claude Fable 5.2's real price, and close the Opus 5.5 question
**Done, 18 December** · Path P · Free

**Outcome.** Anthropic lists Fable 5.2 at $8 and $40 per million tokens, not the assumed $10 and $50. Its frontier-check cost fell from $1.51 to $1.21, and the ledgers and run files were corrected.

**Why.** Fable 5.2 was priced as if it cost the same as Fable 5.1. The other half of this check is already answered. Every Opus 5.5 reply in the frontier check stopped normally with no cut-offs, so its 4 unusable answers on indirect answers and 3 on flipped meaning were format failures that stay scored.

**Done when.** Fable 5.2's price comes from Anthropic's price page or the usage page, it is in study.toml, the ledger is corrected, and any changed cost appears in the story with its old and new value.

#### T-008 Count fresh flip pairs that share no row with the discovery set
**Done by the outside review, 18 December** · Path P · Free · Gate G3, too few

**Outcome.** None remain under the original exclusions and at most 36 under looser ones, while 100 more ordinary pairs are available without reading their votes.

**Why.** The methods audit says no screened pair independent of the used rows is left, while the roadmap's first growth option adds 54 fresh pairs. Both can't hold. The lead question can only be confirmatory on flips that played no part in building the test (precedent P5).

**Done when.** A script that reads only screening votes and row ids, never model output, reports how many fresh pairs pass screening, how many are confirmed on held-back votes and which rows they share with any earlier set. The count and the definition used are in the story.

#### T-009 Free fixes to scores, yardsticks and sentences
**Next** · Path P · Waits on nothing · Free

**Why.** Most of the audit's fixes cost nothing, and every chart needs its yardsticks before new rows appear.

**Done when.** Each fix below has a test on an invented example, and the reference file and dashboard show the new rows.
- Forecasts that add to 85 or 105 are rescaled, with slips, abstentions and refusals in a separate compliance rate. The strict score and the charge of 2 per unusable answer stay as sensitivity rows.
- Tie credit is split.
- Relaxed-label and yes-side counts sit beside the strict flip counts. Rescoring the pilot with the neutral rule off reproduces the audit's 22, 19, 23 and 21 of 46.
- The context gain is reported raw, against a recalibrated reply-only forecast and against the usual mix.
- Emotion gets signed leans, separation scores, and unanimous matches beside always saying sadness. CEI intervals resample scenarios within subtype, a drop-one-reader check shows reader dependence, and the wider reader-sample interval is a sensitivity row (precedent P8).
- Sarcasm gets two-way clustered intervals.
- Every test shows the readers-predicting-each-other score and the noise floor, marked as references no model can reach (precedent P3). The yardsticks reproduce .441, .546, .309, .248 and .448.
- The shuffle control is reported without its scale, and each model is softened toward the same reference it is compared with.
- Results are broken down by reader agreement into unanimous, majority and split items (precedent P1).
- The spread of both-right counts across other hash orders, and across rotating which 2 of the 5 votes screen, is reported (precedent P5).
- "Fewer than half" in the README, "helped only two" in docs/results.md, and the matching lines in CONTEXT.md, the status file and the dashboard are replaced with the audit's corrected sentences.

#### T-010 Statistics module, tested on simulated data
**Next** · Path P · Waits on nothing · Free

**Why.** The paper reports intervals, comparisons against references with Holm correction, and rank ranges. Resampling the wrong unit gives confident nonsense, and ranks read off bootstrap draws can mislead when models are nearly tied (precedents P8 and P9).

**Done when.** Paired clustered intervals resample Circa pairs within setting, CEI scenarios within subtype, and sarcasm writers crossed with situations. Rank sets come from simultaneous pairwise comparisons, and any chance of being best is labelled descriptive. Each test is its own Holm family. A drop-one-setting, subtype, situation or reader check reports whether any range moves. On simulated data with a planted gap, 95% intervals cover the true gap in 93 to 97 of 100 runs, rank sets hold the true rank at their stated rate on near-tied models, and the module reproduces the audit's clustered interval for Haiku's sarcasm context gain, from −.129 to +.012.

#### T-011 Confirm every row of the precedent map
**Now** · Path both · Waits on nothing · Free

**Why.** The owner wants every method checked for validity and precedent. The [precedent map](docs/precedents.md) is drafted from the precedent search, but no row has yet been confirmed by someone who opened the source, and eleven choices have no linked precedent yet.

**Gate.** A supported choice stays. A choice contradicted by stronger work goes to the owner with an alternative before the freeze. A choice with no precedent stays only with a stated reason and a sensitivity row.

**Done when.** A reviewer from another model family, or a person, has opened every cited source and marked each row confirmed, corrected or removed, with the section it rests on. The search has looked for a linked source for each item in the no-precedent table. The freeze document names each unsupported choice's sensitivity row.

#### T-012 Settle what the letter-scored rows can say
**Next** · Path P · Waits on nothing · Free, runs locally

**Why.** First-letter probabilities often disagree with a chat model's written answer, and GPT-2 puts only 1% to 3% of its next-word probability on the letters, so it is mostly not answering (precedent P13).

**Done when.** GPT-2 is marked unscored. Mistral 7B Instruct's letter forecast is compared with its written answer on a small hash-picked subset. A letter row counts as reading only if it beats the even split and the usual mix on the same rows. Whether to add an arm that scores each answer's wording with a length correction is written in the story.

#### T-013 Triage the second audit's findings
**Blocked, waiting on the audit** · Path both · Waits on the second audit · Free · Gate G4

**Why.** The second audit has already corrected the timeline and found the retirement dates, the undefined ranking statistics and the untested paid scripts. More findings are coming.

**Done when.** Every finding has a verdict and either a ticket or a written reason for no change. The methods audit gains a second-audit section. It counts how many of the second audit's findings the first audit already had, as a rough check of how independent the two were (precedent P15).

### Phase 2. Owner decisions in one sitting

#### T-014 Owner decisions before the freeze
**Blocked, waiting on the owner** · Path both · Waits on T-007 and T-008 · Free

**Why.** Settling these together keeps the freeze on time. Each has a recommendation.
1. **Call settings.** Recommended, one policy, each model at the lowest thinking it allows with the provider's default sampling, written per model. The alternative is two panels that can't be compared with each other.
2. **Flip-set growth.** Fresh pairs if T-008 finds enough. Otherwise the reuse pool of 98 candidates, 92 confirmed, for about $1.50 as an exploratory precision check, or keep the 46 as they are.
3. **Claude Fable 5.2 in the lineup.** About $6.5 for a full suite on the assumed price, rechecked by T-007.
4. **Runner code in the private repo.** Recommended, with no keys, data or raw records and a test that proves it.
5. **Gemini billing.** Settled for Path P, since Gemini 4 Carbon has no free tier and it ran. Still open for Path H, whether the Google project's terms keep prompts out of training.
6. **The LeWiDi sarcasm download and the emails to dataset authors**, drafted for the owner to send himself.
7. **The PDF route and arXiv.** Whether to approve the tectonic download, and whether the owner's arXiv account can already post to cs.CL.
8. **A holiday calendar.** The days the owner can review, so the freeze lands on one he confirms.
9. **Timestamping the freeze.** An embargoed OSF registration, which needs an account, a public hash timestamp, which needs nothing, or neither.

**Default.** If an answer hasn't come by the freeze date, the recommended answer goes into the draft protocol marked as waiting for his yes, and nothing beyond the paid checks before the freeze is paid for.

**Done when.** Each answer is recorded in the owner's own words in the story, the status file and the follow-up protocol.

#### T-015 Draft the emails about Circa's licence and Sarcasm-Friends
**Next** · Path P · Waits on nothing · Free

**Why.** Circa's README names CC BY 4.0 but links BY-SA 4.0, and Sarcasm-Friends lists no licence. Releasing only aggregates and invented examples avoids redistributing rows either way, but the paper should say which terms it relied on.

**Done when.** Drafts are with the owner to send himself, and any answer is recorded. Without an answer the release stays aggregates only, and Sarcasm-Friends stays out of every run.

### Phase 3. Rules before runs, and the runner

#### T-016 Commit an addendum fixing the rules for every run before the freeze
**Next** · Path P · Waits on T-006 · Free

**Why.** Rules come before results. The order bridge, the 224-item subset, the emotion order arms, the settings bridge and the version 2.1 rerun have no committed rules yet.

**Done when.** For each run, the addendum in the [follow-up protocol](docs/followup-protocol.md) fixes the items, settings, comparison and threshold, and what each outcome changes. It includes G5's re-pointed order rule, G8's settings threshold, G9's decline threshold, and a statement that no direction is predicted for thinking (precedent P14). It is committed before any of those runs sends a request, and the story's ledger shows that order.

#### T-017 Write the exposure probe rules, Circa first
**Next** · Path P · Waits on T-011 · Free

**Why.** Circa has been public since 2020, before every hosted model, so the frontier models' strength on it could partly be recall. A reply-text probe doesn't reach what the score rewards, which is knowing how readers voted, and Circa replies are short enough that completions match by chance (precedent P11).

**Done when.** The rules are committed before any probe runs, with each probe's items, chance rate and flag rule.
- A guided completion, the dataset named, against the same request without the name, counted by exact match on the reply.
- A quiz picking the original reply among three paraphrases, with a control quiz of about 30 newly written items as the chance rate, noting that those items differ in style and date.
- A label probe asking for Circa's released label on rows where readers split, read against the model's own usual label rates.
- A free local check comparing how surprised GPT-2 and Mistral 7B are by Circa rows, labelled weak.
- Each dataset's exposure date read from its public GitHub history, and dated model snapshots used rather than reported cutoffs.
- Results worded as found evidence or found none, never as clean.
- Either a closer reference task for the emotion contrast (T-104), or a caption in table T4 saying Circa can't absorb the capability gain.

#### T-018 Per-model settings in study.toml, and one runner that refuses anything else
**Next** · Path P · Waits on T-014 · Free

**Why.** No file fixes how a new model is called. Known traps are that Claude 4 and later refuse temperature and top_p together, Anthropic's 2026-10-21 API version refuses any temperature so Haiku 4.5's temperature-0 anchor pins version 2023-06-01, and Gemini takes a thinking level and never a temperature.

**Done when.** One committed runner reads every lineup model's exact id, route, API version, thinking level, token cap and timeout from study.toml. A test shows it refuses an unlisted model or setting, and a dry run builds every request without sending any. Gemma's tag digest is recorded.

#### T-019 Records that describe themselves, a budget guard, and tests for the paid scripts
**Next** · Path P · Waits on T-018 · Free

**Why.** Saved records only echo the model name that was asked for, so a silent model change or hidden thinking can't be seen, and a reply cut off at the cap would score as the worst answer. The second audit found the scripts that spend money have no tests.

**Done when.** Each record keeps the provider, the requested and resolved model, the response id, OpenAI's fingerprint or Gemini's model version, the finish reason, reasoning tokens per item, the API version, a prompt digest and the time window in UTC. Tests with a fake provider show a cut-off and a timeout marked as harness failures and never scored, the guard refusing a test whose reserved cost would pass its cap, a stop file halting a run within one request, and a privacy check failing on a planted source sentence. A test fails if a key, a prompt with source text or a raw row could reach git.

#### T-020 Prompt version 2.1 for the reduced views
**Next** · Path P · Waits on nothing · Free

**Why.** The reply-only prompt asks about a question it doesn't show, and Gemma declined 65 of 100 such prompts, which made its context gain look huge.

**Done when.** A test shows version 2.1 differs from version 2 only by one sentence in each reduced view saying what is hidden, the full view is unchanged byte for byte, and the new prompt digests are in the comparison notes.

### Phase 4. Paid checks before the freeze

Every paid ticket starts with a small trial, has its own dollar cap and stop file, and records its spend in the ledger.

#### T-021 Order bridge, the fixed-order models rerun shuffled on the frontier check's 400 rows
**Done, 18 December** · Path P · Commit `fda5037` · Part of the $12.89 round · Gate G5, a headline

**Why.** No fixed-order row can share a table with shuffled ones. GPT-4.1 mini, DeepSeek V4.1 Flash, Gemma 4 31B, GPT-4o mini, GPT-4o and Claude Opus 4.5 rerun on the 200 indirect-answer and 200 flipped-meaning rows Haiku already ran both ways, full view, original settings. Opus 4.5 matters most, since it got 32 of 46 flips in the fixed order. The frontier runner already shuffles and records finish reasons, so this doesn't wait for T-018, and it saves shuffled rows from the four retiring models early. Their full shuffled rows on every test come in the main run (T-038).

**Done when.** One run file gives each model's loss and flips under both orders on identical rows, with fixed-minus-shuffled changes and intervals beside Haiku's. The fixed-order notes on the dashboard and in the status file are updated, and G5's outcome is in the story.

#### T-022 The 224-item repeat-and-reversed subset
**Done, 18 December, for all 11 models** · Path P · Commit `fda5037` · Part of the $12.89 round

**Why.** The older-model protocol fixed this subset before those runs, and nothing has run on it yet. It holds 60 emotion scenarios, 25 Circa pairs, 32 sarcasm writers and 25 flipped-meaning pairs. Asking each item again unchanged and reversed gives each model's run-to-run noise and order shift, which sets the smallest gap worth reporting (T-031).

**Done when.** GPT-4.1 mini, Haiku 4.5, GPT-4o mini, GPT-4o and Opus 4.5 each have repeat and reversed rows, with each model's noise and order shift and their intervals, well before 14 January.

#### T-023 Format and thinking trials, 20 items per new lineup model
**Next** · Path P · Waits on T-018 and T-019 · About $1

**Why.** Each model's cap and spend come from a trial. A 20-item trial is too small to drop a model on, since a model that is really 97% valid would miss a 95% bar about one time in eight.

**Done when.** Each new model has a trial record with its valid share, median and 90th-percentile reasoning tokens and projected cost, and a cap of that projection plus 30% in study.toml. A model under 90% valid is flagged to the owner. Cut-offs get the cap raised once. Format failures never get a model-specific prompt. A projection above Gemini 4 Carbon's $15 cap or Kimi K3.1 Pro's $7 cap moves that model to the smaller frozen set of flipped meaning, emotion and the Circa full view. Models leave the lineup only on their main-run validity (G15).

#### T-024 Listener and speaker-guidance arms on emotion, frozen at `5ee4cf4`
**Done for the listener arm, 18 December** · Path P · Commits `fda5037` and the same-day check after `ffa5c39` · About $4.60 · Gate G6, fired. The speaker-guidance arm is still open.

**Why.** CEI's written instructions say speaker while its sample screen says listener. GPT-4.1 mini, Haiku 4.5, Astra and Opus 5.5 run the listener wording on 300 scenarios, and the two pilot models also run the speaker guidance, each compared with its own speaker run on the same items.

**Done when.** Each model has a paired change with an interval, unanimous matches sit beside the 35% from always saying sadness, and G6's outcome is in the story.

#### T-025 The frozen emotion order arms on the two pilot models
**Next** · Path P · Waits on T-016 · About $0.6 · Gate G7

**Why.** CEI always lists emotions alphabetically, and four models put 41% to 51% of their probability on anger and trust, the first and last, against readers' 28%. The rotation, repeat and named-key arms run on 140 scenarios for GPT-4.1 mini and Haiku 4.5 as frozen. The named-key arm is the only test of the alignment error an ordered list of eight numbers can cause. The planned extension to DeepSeek, Gemma, Astra and Opus 5.5 is cut, since balanced orders in the main run give every model's probability by listed position, and the follow-up protocol records it as registered and not run.

**Done when.** Each of the two models has its probability by listed position with intervals, split into the share that moves with position and the share that stays with the label, and G7's outcome is in the story.

#### T-026 Settings bridge with a thinking-on arm
**Done for Claude Opus 4.5 and Claude Haiku 4.5, 18 December** · Path P · Rule `8b30f36` · $18.46 · Gate G8, fired. GPT-5.4's arms are still open.

**Why.** Every pilot anchor ran with thinking off, so a bridge that varies only temperature and cap can't show what thinking does. Claude Opus 4.5 and GPT-5.4 run three arms, the pilot settings, the one-policy settings and thinking on at low effort, each twice on 300 emotion and 200 flipped-meaning prompts under shuffled orders. Published work points both ways on thinking and social reading, so no direction is predicted (precedent P14).

**Done when.** Six runs, one per arm and model, each with paired changes and intervals, the thinking arm's measured tokens and cost recorded, and G8's outcome in the story and the freeze document.

#### T-027 Reply-only rerun under prompt version 2.1
**Next** · Path P · Waits on T-016 and T-020 · A few cents · Gate G9

**Done when.** Each of the four pilot models has its decline count under versions 2 and 2.1 and its context gain measured three ways, in one run file, and G9's outcome is in the story.

#### T-028 Circa exposure probes
**Next** · Path P · Waits on T-017 · About $3 · Gate G10

**Why.** If newer models remember Circa, part of their lead could be recall. The probes run on GPT-4o mini, GPT-4o, Opus 4.5, Haiku 4.5, GPT-4.1 mini, Astra, Opus 5.5, Carbon and Fable 5.2.

**Done when.** The run starts with a one-item trial. Each probe's rate with its interval sits beside its chance rate from T-017, and G10's outcome is in the story.

#### T-029 Guard the four retiring models
**Next** · Path P · Waits on T-021 and T-022 · Within those tickets and the main run · Gate G11

**Why.** GPT-4.1 mini anchors the pilot. GPT-4.1 mini, GPT-4o and GPT-4o mini shut down on 14 January and Claude Opus 4.5 on 22 January, per the second audit. The older controls and the exposure contrast need their rows.

**Done when.** The dates are checked on OpenAI's and Anthropic's deprecation pages by 22 December. Each model's bridge rows, subset rows and version 3 rows, or its exit and the reason, are saved before its date.

### Phase 5. The freeze

#### T-030 Recompute the budget from measured costs
**Next** · Path P · Waits on T-007 and T-023 · Free · Gate G12

**Why.** The estimates that pushed the plan toward $105 to $118 came before any of these models had run, and measured costs have come in well under them.

**Done when.** A ledger lists every paid ticket with its estimate from measured cost per prompt, its cap and its stop file, the total matches the sum of the rows, and the owner's answer is recorded if the total passes the stop.

#### T-031 The smallest gap worth reporting, and power for the lead question
**Next** · Path P · Waits on T-008, T-022 and T-026 · Free · Gate G13

**Why.** Among 15 to 20 models only gaps of about .137 on indirect answers, .069 on emotions, .105 on sarcasm and .162 on flipped meaning are detectable. With about 50 fresh flips, frontier models near 91% and Opus 4.5 near 70% give roughly a three-in-four chance of finding a real gap of that size, and less if Opus 4.5 holds up under shuffled orders.

**Done when.** The freeze document holds, per test, the smallest gap worth reporting given the noise, at least twice the measured run-to-run noise and named as chosen for resource reasons (precedent table N9). It holds the gap the lineup can detect 80% of the time, a power simulation for each G18 comparison from measured flip rates, the number of fresh flips needed, and the exact sentence the paper prints.

#### T-032 Declare the secondary scores and breakdowns
**Next** · Path P · Waits on T-011 · Free

**Why.** Different proper scores can rank forecasters differently, and readers from the LeWiDi community will ask why Brier (precedent P2). Declaring the secondaries now means none is picked after seeing results.

**Done when.** The freeze document lists total variation on every test, the ranked probability score on Circa's yes-to-no axis, Wasserstein distance for CSC in an appendix beside LeWiDi, log loss with a stated floor, skill within each setting, subtype or situation against its matched yardstick before averaging, the split into miscalibration and discrimination, a graded flip score from the change in yes-side probability between the two questions, the softened score as a secondary, the agreement breakdown, and the charge of 2 per unusable answer as a sensitivity column. It names the primary yardstick for each test.

#### T-033 Version 3 analysis code, tested end to end with model names hidden
**Now, built and repaired** · Path P · Waits on T-009, T-010 and T-032 · Free

**State on 18 December.** `analysis_v3.py` builds every number, table and figure the paper draft names, and every test runs. The three bugs the outside review found are fixed with tests. The story picker follows protocol section 15's order, so no favourable story is picked after L fails and Story B needs S2's two one-sided tests. A record counts as the owner's only with every field the game writes and no STUB marker, and a ratings file with STUB markers can't say stub false. Gate G6 is computed under both committed rules. Softened emotion numbers and planning power each name their answer order. Still to do before the freeze, model names behind codes in the analysis inputs and the outputs checked against values worked by hand.

**Why.** A rule written in prose can still bend in code once data arrive. The reviewers are partly from the same model family as some of the evaluated models (precedent P15).

**Done when.** One command builds tables T1 to T6, figures F2 to F10 and every numbered claim from an invented run file, and a test checks the outputs against values worked by hand. Model names sit behind codes in the analysis inputs until the frozen code has run. The code's commit is in the freeze document.

#### T-034 Pre-write the lead findings and the results that would count against the hypothesis
**Next** · Path P · Waits on T-014 and T-031 · Free

**Done when.** The freeze document holds G18's rule and the full sentence for each of stories A to D, plus the results that would count against the hypothesis, a model that flips whenever any context appears and a model no better than the word counter.

#### T-035 Write and commit protocol version 3
**Later** · Path P · Waits on T-011, T-014, T-017 to T-019, T-021 to T-034, and any critical finding from T-013 · Free

**Why.** Everything that decides a result is written before main-run data exist.

**Done when.** The document and its code are committed before any main-run request. It fixes the items with an id digest per set, the 16 balanced orders, the flip definition by yes side, no side and neutral, the primary and secondary scores and yardsticks, comparisons against two yardsticks and one anchor with a Holm family per test, the rank-set method, the resampling unit, draw count and seed, the smallest gap, the unusable-answer rule and the 95% valid floor. It also fixes the lineup with ids and caps, the cut order, the exposure rules, the outcomes of G5 to G13, and the rule that frontier answers are reused only when prompt, order and settings match byte for byte. It fills in the template for analysing data already seen, starts a departures table, and labels every choice made after the pilot as exploratory. The analysis code's commit matches T-033, and a test fails if the runner's settings or items differ from the document.

#### T-036 A skeptic reviews version 3, then the owner says yes
**Later** · Path P · Waits on T-035 · Free · Gate G14

**Done when.** A reviewer from another model family, or a person, lists objections and each is answered or fixed. The owner's yes to the lineup, caps and cut order is quoted in the story.

#### T-037 Timestamp the frozen protocol outside the private repo
**Later** · Path P · Waits on T-036 · Free

**Why.** A reviewer can't verify when a private commit was made (precedent P7).

**Done when.** The freeze document links the registration or the timestamp proof the owner chose in T-014 before the main run's first request, or says the paper relies on commit times alone.

### Phase 6. Main run

#### T-038 Batch 1, the anchors and older controls
**Later** · Path P · Waits on T-036, T-037 and T-029 · About $6

**Why.** The seven fixed-order models need version 3 rows to sit beside the rest. GPT-4.1 mini, GPT-4o, GPT-4o mini and Claude Opus 4.5 go first, then Haiku 4.5, DeepSeek V4.1 Flash and Gemma 4 31B. Each also answers the 224-item subset twice more.

**Done when.** Each model has one write-once run file per test, at least 95% valid answers or a stated reason, and a ledger row.

#### T-039 Batch 2, current mid-tier and small models
**Later** · Path P · Waits on T-036 and T-037 · About $12 to $18 including the second draw

**Why.** A spread of size and release date within each maker is what lets the paper say whether following readers comes with capability. The models are GPT-6.2 Sol, GPT-6 Luna, Claude Sonnet 5.5, Claude Haiku 5.5, Gemini 4 Hydrogen, Kimi K3.1 Pro, Qwen3.6 35B, GLM-5.4, GLM-5.3 Flash, Mistral Large 4 and Muse Spark open. Providers are interleaved in time so a change at one company doesn't line up with one block of results.

**Done when.** Each model has one run file per test and a ledger row, the run log shows providers interleaved, and any model short of 95% valid has its reason recorded.

#### T-040 Batch 3, the frontier models
**Later** · Path P · Waits on T-036 and T-037 · About $18 to $22 with Fable 5.2, less without

**Why.** The frontier check covered only two tests on reused rows. Astra, Carbon, Opus 5.5 and Fable 5.2 if added now run every test under balanced orders, plus the second draw. Astra and Opus 5.5 answered emotions only in alphabetical order, so those rows are redone.

**Done when.** Each model has version 3 run files for every test plus the 224-item subset twice more, and any reused flipped-meaning answers are marked with their original run date.

#### T-041 Drift check at the start and end of the main run
**Later** · Path P · Waits on T-038 and T-040 · About $0.25 · Gate G15

**Why.** A provider can change a model without changing its name. Haiku 4.5 and GPT-4.1 mini answer the 300 shared emotion prompts at both ends of the window. This catches changes to those two models only (precedent table N7).

**Done when.** Both runs sit in one file with the change and each model's repeat noise beside it. GPT-4.1 mini's end point lands before 14 January, or Haiku 4.5 carries the end point alone.

#### T-042 The free CEI lean check on every new model
**Later** · Path P · Waits on T-039 and T-040 · Free

**Done when.** Each new model's lean toward CEI's released labels, read against its own usual label rates, is in table T4 with its stated limit, that it can't see memory of individual votes.

#### T-043 Thinking effort within one model, on the flipped-meaning set
**Later** · Path P · Waits on T-036 · About $3

**Why.** It is the only clean answer to whether thinking, rather than the model, drives a gap, and more thinking can make models more confident, which the score punishes (precedent P14). GPT-6 Luna at low and high, Claude Haiku 5.5 with thinking at low and high, and Gemini 4 Hydrogen at high each run the whole flipped-meaning set against their lowest-setting runs.

**Done when.** Each model's paired change from its lowest to its higher setting, with intervals, is in the robustness table, and score is plotted against reasoning tokens or dollars.

#### T-044 Quality and budget check after each batch
**Later** · Path P · Waits on T-038, T-039 and T-040 · Free · Gate G15

**Done when.** After each batch the ledger, the spend projection and each model's valid share are on the dashboard, any cut or unlock taken is recorded here, and the coverage table of compliance, cut-offs and cost is built from run files with every exclusion named.

### Phase 7. Analysis and its gates

#### T-045 Run the frozen analysis
**Later** · Path P · Waits on T-044 and T-033 · Free

**Done when.** Tables T1 to T6 and every planned comparison come from one command on the run files. Model codes are revealed only after that run. Every departure from the frozen plan is listed with its reason. The frontier check's eight comparisons are restated with a Holm correction as a sensitivity check.

#### T-046 Exposure gate
**Later** · Path P · Waits on T-028, T-042 and T-045 · Free · Gate G16

**Done when.** Table T4 lists each model's dated snapshot against each dataset's public date from its GitHub history, every probe rate against its chance rate, the lean check and the older-against-newer contrast. Each flag is named, and the story lists the claims each flag limits.

#### T-047 Ceiling gate on flipped meaning
**Later** · Path P · Waits on T-045 · Free · Gate G17

**Done when.** The ceiling check with intervals is in the results, the graded flip score is reported beside the both-right count, and the matching sentence is in the draft abstract.

#### T-048 Lead gate, picking the pre-written finding
**Later** · Path P · Waits on T-034 and T-045 to T-047 · Free · Gate G18

**Done when.** The chosen sentence is in the abstract with its interval and its number of flips, and the story records which story applied.

#### T-049 Setting effect on indirect answers, three ways
**Later** · Path P · Waits on T-045 · Free

**Done when.** Each model's gain from seeing the setting, raw, against a recalibrated reply-only forecast and against the usual mix, with intervals, is in one table and figure F3, with declines and abstentions counted separately.

#### T-050 Emotion as a diagnostic, never a ranking
**Later** · Path P · Waits on T-045 and T-024 · Free

**Why.** A label mix that never reads the scenario beats every model on emotions (.834), so emotion shows how models lean, not who reads best.

**Done when.** The emotion ladder and lean table are built from run files, the fitted softening weight is shown for every fold (precedent P10), and no sentence in the draft ranks models on emotion.

#### T-051 Sarcasm calibration and signal
**Later** · Path P · Waits on T-045 · Free

**Done when.** Raw and softened loss sit beside the situation rate (.448), with a within-situation ranking measure and two-way clustered intervals, and the error bars are named "more sarcasm than observers heard" and "less than observers heard".

#### T-052 Robustness and measurement findings
**Later** · Path P · Waits on T-021, T-026, T-041 and T-045 · Free

**Done when.** One robustness table gives the Haiku diagnosis, the order bridge, every model's probability by listed position, the spread of loss across the 16 orders beside repeat noise, the settings bridge, the listener arms, the second draw, drift and the letter-scored table, each as a paired change with an interval. Naive and clustered interval widths are shown side by side once.

#### T-053 Exploratory results on the original 46 flips
**Later** · Path P · Waits on T-045 · Free

**Done when.** Strict, relaxed and side-based counts for every model, the spread across hash orders and the comparison with the fresh flips sit in one table labelled exploratory.

#### T-054 Independent reproduction, and a skeptic on every claim
**Later** · Path both · Waits on T-046 to T-053 · Free, or a few dollars for a reviewer from another model family

**Done when.** A second agent rebuilds every number from saved records into identical run files. A few known errors are planted before the review and the count found is recorded. A reviewer from another model family, or a person, tries to refute every claim, and every refuted claim is cut or reworded.

### Phase 8. Figures and writing

#### T-055 Design figure F1 with an invented exchange
**Next** · Path P · Waits on nothing · Free

**Done when.** F1 shows one reply under two questions, readers flipping in one pair and holding in the other, and the two screening and three scoring votes. Its example is confirmed absent from Circa, CEI and CSC by exact and near match, and it follows [the figure guide](docs/figures.md).

#### T-056 Headline figure F2, following readers
**Later** · Path P · Waits on T-048 · Free

**Done when.** Committed code draws one point per model, flip rate on confirmed flips against flip rate on stable pairs with intervals, marking the never-changes corner, the word counter and the diagonal a randomly changing model sits on. A table of its values sits beside it, and its caption names the rows.

#### T-057 The remaining figures
**Later** · Path P · Waits on T-045 · Free

**Done when.** One command builds F3 to F10 from run files. F10 shows rank ranges as interval plots, a panel plots score against reasoning tokens or dollars, and four figures move to the appendix. Each has a values table and passes the figure guide.

#### T-058 Generate every number from run files, and test it
**Next** · Path P · Waits on T-019 · Free

**Done when.** A script writes every number the paper uses into one generated file, and a test fails if any number in the draft is missing from it or differs from it.

#### T-059 Draft related work from the checked precedent map
**Next** · Path P · Waits on T-011 · Free

**Done when.** The section names the closest work on forecasting disagreement, indirect answers, minimal pairs, option order, emotional intelligence and the name overlap with Beneath the Surface, and every citation is a confirmed row in the precedent map.

#### T-060 Draft data, design and methods from the frozen protocol
**Later** · Path P · Waits on T-035 · Free

**Done when.** Sections 4 and 5 are drafted, with one invented worked score, the trace of rows from source to scored items, what readers and models each saw, the split of screening and scoring votes named as the defence against selecting and scoring on the same data, and Circa's licence conflict.

#### T-061 Draft results and discussion
**Later** · Path P · Waits on T-054, T-056, T-057 and T-058 · Free

**Done when.** Sections 6 and 7 are drafted with every number pulled from the generated file, and each finding comes with its strongest rival explanation and the result that tells them apart.

#### T-062 Limitations, ethics, AI-assistance disclosure and the checklist
**Later** · Path P · Waits on T-013 and T-054 · Free

**Done when.** Limitations covers every threat in the outline and every audit finding not fixed, including that models forecast 100 readers but are scored against 3 to 5, that the flips hold clear answers only and say nothing about how common flips are, and that the reluctant-yes question is open. The ethics section names each dataset's terms and which providers received public text. The disclosure says AI agents designed, ran and analysed the study and that Claude Opus 5.5 is among the evaluated models. ACL's Responsible NLP checklist is filled in.

#### T-063 Title, abstract and introduction last
**Later** · Path P · Waits on T-061 · Free

**Done when.** The title and one-sentence finding follow the story G18 picked, and the abstract gives the lead comparison against its references with its interval, the number of fresh flips and the model versions.

#### T-064 Cold read of the whole draft
**Later** · Path P · Waits on T-055 and T-061 to T-063 · Free

**Done when.** A reviewer who hasn't seen the work checks the draft against [the writing guide](docs/writing.md) and the figure guide, lists every mismatch between abstract, captions and conclusion, and each one is fixed or cut.

#### T-065 Owner review of every claim, and an outside reader if one can be found
**Later** · Path P · Waits on T-064 · Free · Gate G19

**Done when.** The owner has approved or cut every claim. Candidates for an outside reader with an NLP background are named by 10 January. If one reads the draft, every comment is answered, and an error in a number or method sends that section back through T-054. If none is found by the end of the review, the preprint goes ahead on the owner's review alone and the story says so.

### Phase 9. Release

#### T-066 Check arXiv endorsement and set up the PDF build
**Blocked, waiting on T-014** · Path P · Free · Gate G19

**Done when.** The owner's endorsement status is recorded, and if the tectonic download is approved the ACL template builds a one-page test PDF on this Mac.

#### T-067 Build the PDF
**Later** · Path P · Waits on T-065 and T-066 · Free

**Done when.** The PDF builds from committed sources with one command, the figures are embedded, and the number check passes on the built text.

#### T-068 Assemble the aggregate-only release
**Later** · Path P · Waits on T-065 and T-015 · Free

**Done when.** The package holds results files, the runner without keys, frozen protocols and the dashboard's offline build, with a licence file naming each source's terms and no per-item votes or prompts with source text. A fresh copy passes the tests and the project check, and the privacy check finds no source text, keys or private paths.

#### T-069 Owner decides whether code and aggregates go public
**Done, 18 December** · Path P · Free · Gate G19, yes

**Outcome.** The owner made the whole repository public, their writer replies and the raw model answers included, under the MIT license. Full-text copies of other people's papers were removed first in `d6e27c1`.

**Done when.** The owner's answer is recorded. If yes, a public repository built from a fresh history passes the privacy check before the preprint. If no, the paper says code and aggregates are available on request.

#### T-070 Push the paper to the private repo
**Later** · Path P · Waits on T-067 · Free

**Done when.** The PDF, its sources, the generated number file and the figure code are committed and pushed, tests pass, and the story's ledger shows the final spend.

#### T-071 Post the preprint
**Later** · Path P · Waits on T-066, T-069 and T-070 · Free · Gate G19

**Done when.** The owner has submitted it after approving the final PDF, and the arXiv id is in the README and the story.

#### T-072 Anonymised copy for peer review
**Optional** · Path P · Waits on T-071 · Free

**Why.** Every commit names the author and the handoff links the repo (audit item M47).

**Done when.** A copy built from a fresh history with a neutral author holds no identifying name, link or path, and its link works without signing in.

#### T-073 Submit to a venue
**Optional** · Path P · Waits on T-072 · Free

**Done when.** The submission is made to the next ACL Rolling Review cycle the owner picks, with its dates checked on the cycle's site, and its id is recorded privately.

### Path H. The reluctant-yes set, planned as the second paper

The [new-set plan](docs/new-set-sources.md) holds the detailed design, sources, costs and consent steps these tickets follow.

#### T-074 Finish the search for consented real messages
**Now** · Path H · Waits on nothing · Free

**Why.** Each seed has to be a real reply its writer agreed to share for research. Private chats without everyone's consent, including screenshots posted online, are out. The plan ranks seven sources and rules out BOLT, whose terms forbid showing its text to paid readers, but no source has been counted yet.

**Done when.** A shortlist gives each source's consent wording, licence, size, number of request-and-reply exchanges, whether anyone else's words appear, and whether its text may be sent to model providers. The local count of short replies like "i guess" or "fine" in the open sources is done, with the files kept outside git.

#### T-075 Owner gives Path H a go and a ceiling
**Blocked, waiting on the owner** · Path H · Waits on T-074 · Free · Gate H1

**Done when.** The owner's decision and ceiling are in the story.

#### T-076 Pick the source route
**Blocked** · Path H · Waits on T-075 · Free · Gate H2

**Done when.** The route and its reasons are in the story, and any elicited route carries the owner's explicit yes.

#### T-077 Pick who reviews the study's ethics
**Blocked** · Path H · Waits on T-075 · Free · Gate H3

**Done when.** The review route, its expected time and its quoted cost are in the story.

#### T-078 Write the protocol and consent materials
**Later** · Path H · Waits on T-076 and T-077 · Free

**Why.** Consent has to cover each use on its own, which means research use, readers seeing the message, named model providers whose terms keep it out of training, and publishing aggregates. Releasing the item itself needs a separate yes.

**Done when.** The protocol, consent sheets, reader instructions and debrief are drafted for adults only and favour requests only, with no sensitive topics, a withdrawal date and a deletion date. Only each donor's own words are rated. The study design doc changes from deferred to active only after approval, and nothing about participants is in git.

#### T-079 Privacy, storage and provider plan
**Later** · Path H · Waits on T-076 · Free

**Done when.** The plan covers storage outside git with limited access, de-identification that replaces names and drops any exchange that can't be cleaned, and which providers may receive the text with their retention terms, including the Gemini question from T-014. A skeptic has reviewed it for re-identification risk, and it is attached to the ethics submission.

#### T-080 Submit for ethics review and get approval
**Later** · Path H · Waits on T-078 and T-079 · $0 through a university, or about $500 to $1,315 for an external board · Gate H3

**Done when.** The approval or exemption is filed privately and its reference number is in the story. Nothing is collected before it.

#### T-081 Collect and de-identify the seed replies
**Later** · Path H · Waits on T-080 · Cost depends on the route, about $640 to $690 for the Prolific writing task

**Done when.** Seeds are stored privately with their consent records and de-identified. Writers' own private answers about what they meant are kept apart from reader votes. Exclusions are counted without keeping rejected text.

#### T-082 Have people write the earlier histories
**Later** · Path H · Waits on T-081 · About $620 to $670

**Why.** Text written to order carries cues a simple counter can exploit, and AI-written histories risk circular, unnatural text (precedent P12).

**Done when.** Every family keeps its request and reply word for word across a welcoming history, a burdened history, no history and, for some families, an irrelevant change. The histories are written by people who don't know the hypotheses, with no AI drafting, and authorship is recorded.

#### T-083 Separate checkers confirm the histories read naturally
**Later** · Path H · Waits on T-082 · About $300 to $330 · Gate H4

**Done when.** Three people who didn't write each history rate whether it could be real and whether the reply fits, never whether it sounds reluctant, and the kept versions pass the plan's rule.

#### T-084 Practice round on the pilot families
**Later** · Path H · Waits on T-083 · About $250 to $270 · Gate H5

**Done when.** Enough readers per version to see whether histories move them, 15 in the plan, have rated the pilot families. The pass rule written before the pilot is applied, the free-text reasons are read, and the pilot families stay out of the main set.

#### T-085 Set the sample size by simulation
**Later** · Path H · Waits on T-084 · Free

**Why.** Readers and families both vary, and fewer than about 10 readers per item gives an unstable target (precedent P1).

**Done when.** A simulation from the practice variance, with its code, gives the families and readers per version needed for 80% power on the smallest meaningful shift, at least 10 readers per item, and the cost fits the ceiling.

#### T-086 Preregister the reluctant-yes study
**Later** · Path H · Waits on T-085 · Free

**Done when.** The primary comparison, the manipulation check, exclusions, the error-vote rule, the stop rule and analysis code tested on invented data are frozen and timestamped before any main rating. A registered report is considered.

#### T-087 Collect the main ratings
**Later** · Path H · Waits on T-086 · About $1,530 to $1,640 in the plan's design

**Done when.** Each reader sees one version per family in shuffled order and answers agreement, willingness and irritation separately, with graded scales only ever reversed, never shuffled. Attention checks, blocked copy and paste and a question about AI use are in place. The target is reached by the preregistered rules without anyone looking at model output, and the rating file is frozen and fingerprinted privately.

#### T-088 Check that readers moved and agreed enough to test models
**Later** · Path H · Waits on T-087 · Free · Gate H6

**Done when.** Likely error votes are flagged by the preregistered rule, and the manipulation and reliability checks and their numbers are in the story.

#### T-089 Ask the lineup to forecast the new set
**Later** · Path H · Waits on T-088, T-035 and T-079 · About $100 at most

**Done when.** Each model runs on the frozen study.toml settings, only through providers the consent names, one at a time with a trial first. Its run file sits beside the yardsticks on the same rows, which are the even split, the usual mix, the hedge-word rule, the no-history readers' split, a reply-only word counter and a history-only word counter.

#### T-090 Analyse by the preregistration, and send every claim to a skeptic
**Later** · Path H · Waits on T-089 · Free

**Done when.** The primary comparison, the history shifts, missed reluctance and invented irritation are reported against the yardsticks with family-level intervals, departures are listed, and a skeptic has a verdict on each claim.

#### T-091 Write it up as the second paper
**Later** · Path H · Waits on T-090 and T-065 · Free · Gate H7

**Done when.** The timing decision is recorded here and in the story, and the draft follows the same writing, number and review tickets as Path P.

#### T-092 Data statement and release within consent
**Later** · Path H · Waits on T-090 · Free

**Done when.** A data statement and datasheet are written, items go out only where each writer gave a separate yes, everything else goes out as aggregates, and nothing private is in git.

#### T-093 Delete Path H's private records on schedule
**Later** · Path H · Waits on T-087 · Free

**Done when.** Records are deleted by the date the consent form promised, and the deletion is logged without any content.

#### T-094 Blind review of the next texts models write
**Optional** · Path H · Waits on T-089 · About $680 to $730 including human next texts

**Done when.** Three reviewers who never see model names score every next text for fit, respect and usefulness, flag unsupported accusations of anger, and their agreement is reported.

### Triggered and optional

#### T-095 Fresh human-rated question-swap pairs
**Optional, triggered** · Path P · Triggered by G3, G10, G16 or story C · About $100 to $200 of rater pay and about $2 of model calls

**Why.** If Circa can't settle the lead question, because too few fresh flips exist or newer models may remember it, about 40 question-swap pairs written fresh and rated by about 10 readers per row can. When Path H goes ahead they run as a block in its rater study under the same ethics review, and otherwise they need their own.

**Done when.** An equivalence margin and the set size needed to reach it are fixed before rating. Pairs are written by people, rated under a preregistered rule and scored for the frontier and older models. If frontier discrimination on the fresh pairs is equivalent to the Circa result within the margin, exposure is unlikely to drive it. If it drops toward the word counter, the Circa result is reported as likely inflated. Otherwise the result is reported as inconclusive.

#### T-096 Grow the thinking check to the emotion subset
**Optional** · Path P · Waits on T-026 and T-044 · About $4

**Done when.** The three models in T-043 also run the 140-scenario emotion subset, required if G8 found thinking matters.

#### T-097 Three ways of asking on GPT-4o mini
**Optional** · Path P · Waits on T-044 · About $0.40

**Done when.** Stated percentages, answer-letter probabilities forward and reversed, and 20 samples per row on the 300 emotion and 200 flipped-meaning rows each have their loss, count of distinct forecasts and share of multiples of 5 (precedent P13).

#### T-098 Ask for the model's own reading on a subset
**Optional** · Path P · Waits on T-044 · Under $1

**Done when.** On a hash-picked subset, each frontier model's own direct reading is compared with its top pick for 100 readers, which tests audit item M37.

#### T-099 Extra Circa sensitivity sets
**Optional** · Path P · Waits on T-044 · About $1.50 for the pool, about $1 per frontier model for the twin rows

**Done when.** The 98-pair pool, with intervals clustered by reply, and the 533 twin rows beside their twin panels are scored and labelled sensitivity checks.

#### T-100 Direct exposure probes on emotion and sarcasm
**Optional** · Path P · Waits on T-017 and T-044 · About $3

**Done when.** The direct label question, a word-for-word quiz and CSC continuation run on two models released before and two after CEI went public, and only probes where the older models sit at their measured chance rate are kept in table T4.

#### T-101 Download the LeWiDi 2025 sarcasm splits
**Optional** · Path P · Waits on the owner's yes in T-014 · Free

**Done when.** The file's source, size and published fingerprint are recorded, it is stored outside git, and table T4 marks which scored sarcasm replies sat in a public test set.

#### T-102 Sarcasm-Friends as an independent check
**Optional** · Path P · Needs the authors' written permission before the freeze · About $5

**Done when.** Written permission and a frozen protocol exist before the freeze, or the paper lists it as future work.

#### T-103 A note on whether EQ-Bench ranks predict emotion forecasting
**Optional** · Path P · Waits on T-050 · Free

**Done when.** A paragraph gives the rank correlation with its interval and the date the EQ-Bench numbers were read on eqbench.com, or the note is dropped because they can't be confirmed.

#### T-104 A closer reference task for the exposure contrast
**Optional** · Path P · Waits on T-017 · A few dollars, priced by a trial

**Why.** The older-against-newer contrast needs a reference with the same kind of target to absorb the capability gain, and Circa is a weak one for an emotion test (precedent P11).

**Done when.** An emotion dataset with per-reader votes released before every older model, such as GoEmotions after checking its terms, is scored on a small hash-picked subset for the older and newer models, or table T4's caption says Circa can't absorb the gain.

#### T-105 A free starter set the owner writes now
**Optional** · Path H · Waits on the owner's yes · Free

**Why.** The full reluctant-yes set needs paid writers, readers and an ethics review. A small starter set tests the design today. The owner and a few friends write realistic replies from their own experience, the assistant drafts the earlier histories, people edit them, and at least 10 volunteers rate every version on agreement, reluctance and irritation through a simple form.

**Done when.** About 20 families with three histories each are rated by at least 10 volunteers, every text records who wrote it, the 20-point reluctance shift is checked, and the set is labelled practice material that never enters the published set. Nothing personal is collected, and publishing anything from it still waits on T-080.

#### T-106 Check whether models do better on model-written items
**Next** · Path H · Waits on T-105 or T-087 · Free

**Why.** Models can favour text written by models, their own family most of all ([Panickssery, Bowman and Feng 2024](https://arxiv.org/abs/2404.13076)), and model-written test items carry the writer's habits ([Perez and colleagues 2022](https://arxiv.org/abs/2212.09251)). Any history the assistant drafts could make the set easier for its own family.

**Done when.** Every text in the set records whether a person or a model wrote it, model scores are compared between the two kinds with intervals, and a gap larger than the run-to-run noise sends the model-written texts back to people.

#### T-107 A reviewer from another model family checks the claims now
**Done, 18 December** · Path P · $0.92

**Outcome.** GPT-6.3 Astra and Gemini 4 Carbon each rated every claim. Both upheld the order finding, weakened most others and knocked down two, which the story's chapter 13 lists with each correction. A separate outside audit by a second agent is in [docs/reviews](docs/reviews/2026-12-18-outside-review.md).

**Why.** Every reviewer so far is the same model family as two of the models tested, and the analysis is run by Claude Opus 5.5 (precedent P15). T-054 does this at the end. A cheap pass now catches shared blind spots before the freeze.

**Done when.** GPT-6.3 Astra or Gemini 4 Carbon reads the research story, the frontier rule and its results, with model names hidden where possible, and tries to refute each claim. Every point gets a verdict in the story, and the spend is in the ledger.

#### T-108 Writer game pilot, 40 replies by the owner
**Now** · Path H · Waits on nothing · Free, about 20 to 25 minutes

**Done when.** 40 replies with self-labels sit in the private writer file, the owner notes anything that felt unnatural, and the share of replies whose labels fit their assigned stance is counted.

#### T-109 First model test on the owner's replies
**Next** · Path H · Waits on T-108 and the owner's go-ahead · A few dollars

**Done when.** The rules in docs/writer-game.md run unchanged on the frontier models and the yardsticks, results are reported as how well models read this writer, and the spend is in the ledger.

#### T-110 Grow the writer set, or add writers
**Later** · Path H · Waits on T-109 · Free for the owner, more for other writers

**Gate.** If models already read the owner well above the hedge-word rule, the owner continues to 240 and friends join as writers. If not, the stance cards and situations are revised first.

#### T-111 Ask CEI's authors which person their readers judged
**Next** · Path P · Waits on nothing · Free, an email the owner sends

**Why.** CEI's instructions ask about the speaker and its example screen asks about the listener, and the listener wording improved 9 of 11 models on the same day. Knowing what readers saw decides how the emotion results are read. No wording is ever chosen for fitting readers better.

**Done when.** The owner has sent a short question to the dataset's authors, drafted from the story's chapter 12, and any answer is in the story.

#### T-112 Repeat noise for the frontier models, and a fixed-order run for them
**Done, 18 December** · Path P · Rule `f2d8b4e` · $4.93

**Outcome.** The fixed order flatters frontier models too, much less, material only for Claude Opus 5.5 on indirect answers (+.051). Their repeat noise is 1.3% to 7.3%, and a reversed list moved them beyond twice that in 8 of 16 cases. Gemini 4 Carbon's fixed-order run finished later the same day, with changes of +.006 and +.014, under the .02 rule. See the story's chapters 14 and 15.

**Why.** Both model reviewers said frontier models can't be called robust to order without their own repeat noise, and the order finding is shown only for models first run in a fixed order.

**Done when.** The four frontier models answer the 224-item subset again unchanged, and the Circa tests once in the fixed order, under a rule committed first, with repeat noise and fixed-minus-shuffled changes beside the older models'.

#### T-113 Reporting fixes from the outside reviews
**Next** · Path P · Waits on nothing · Free

**Done when.** Flip counts are read out of 46 with unusable answers as misses everywhere. "Not clearly different" replaces "tie" unless an equivalence margin was fixed first. The emotion chapter shows each model's calibration and resolution under both wordings. Strict, valid-only and jointly valid scores sit in separate columns. Every reference is labelled as label-free, trained or privileged, as the outside review asks.

#### T-114 Stronger and fairer yardsticks
**Next** · Path P · Waits on nothing · Free

**Why.** The outside reviews asked for a word counter on sarcasm, question-only and context-only versions on Circa, and a regularised classifier with reply and question features, so a win isn't only over a weak bar.

**Done when.** Each is in `references.py` with a test, computed on the same rows, and every results chapter shows it.

#### T-115 People forecasting the same splits
**Later** · Path P · Waits on the owner and an ethics decision · A few hundred dollars

**Why.** The biggest missing comparison, per the outside review, is ordinary people forecasting how readers split on the same items, as Meister and colleagues 2025 did.

**Done when.** A small panel forecasts the split on a held-back subset with the same information models get, and the paper compares models against it.

## How this plan was built

It merges two plans written on 18 December, one with two paths and full gates and one held under $100 with measured costs, and applies every fix from a red-team review that checked out against the repo. One fix needed no work, since Mistral 7B's missing rows were already committed (T-004). The precedent map was drafted from the precedent search at the same time. Each finished ticket closes through [the journal workflow](.agents/skills/subtext-journal/SKILL.md), with a story entry, a ledger row, updated tickets and status, and a pushed commit that records which way any gate went.
