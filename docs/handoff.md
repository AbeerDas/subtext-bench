# Handing over to the new laptop

**Written 18 December 2026, the day the old laptop is given away.** This page says where the study stands, what is real and what is a placeholder, what waits on the owner, and what to do next. The step-by-step rebuild is in [the setup guide](setup-new-machine.md). The plan of record stays [the tickets](../TICKETS.md), and what happened and why stays [the research story](research-story.md).

## Start here on the new laptop

1. Follow [the setup guide](setup-new-machine.md) from the top. It clones this branch, reinstalls Python 3.12, downloads the three public datasets at their pinned versions and checks their hashes, and puts the raw runs and the writer replies back in the private workspace.
2. Re-enter the provider keys yourself in the Terminal app, never through Claude Code, with the commands in step 6 of that guide.
3. Start Claude Code in the checkout and give it the first message in step 14 of that guide. It checks everything came back before any ticket starts.

## Where the study stands

These are the findings as of the afternoon of 18 December. The research story and the dashboard hold the details and the intervals.

- **The frontier check passed.** GPT-6.3 Astra, Gemini 4 Carbon, Claude Fable 5.2 and Claude Opus 5.5 beat the reply-only word counter on indirect answers by .107 to .161 and got 40 to 43 of 46 flipped pairs right on both sides. Public data can tell strong readers of indirect answers from weak ones.
- **A fixed answer list flattered the older models.** Rerun with the answer list shuffled, all seven models first run in a fixed order scored worse on the two Circa tests, by .05 to .26, and every one of them now scores worse than the word counter on indirect answers, six of them clearly. Under the rule written before the reruns (gate G5), answer order is a headline measurement finding, and every fixed-order table is history.
- **That is not a scoring bug.** All 4,400 saved shuffled answers match the order they were shown in. Read as the committed rule was written, only GPT-4o mini leans toward particular listed slots, so the drop is mostly unexplained (gate G2, no bug and no lean). A looser reading, chosen only after the table was built, finds three models putting 6 to 8 points too little on the last-listed answer. The owner decides which reading G2 takes.
- **One word in the emotion question changes everything.** Asked how the speaker felt, every model lost to an even guess. Asked how the listener felt, on the same day in the same orders, 9 of 11 models did clearly better, and the four frontier models beat the mix of emotions readers chose within each scenario type (.834) by .04 to .07. CEI's instructions say speaker and its example screen says listener, so its authors are being asked which person readers judged (T-111).
- **Thinking explains most of the flipped-meaning gap.** With thinking switched on, Claude Opus 4.5 went from 24 to 41 of 46 flips right and Claude Haiku 4.5 from 7 to 25, so gate G8 fires and results are reported by setting (story chapter 15).
- **Sarcasm.** Claude Opus 5.5, Claude Fable 5.2 and GPT-6.3 Astra beat the situation reference. Their order among themselves is unresolved.
- **Three outside reviews.** Two models from other families rated every claim, and a second agent wrote [a full audit](reviews/2026-12-18-outside-review.md). All agree the saved scores are right and the order finding holds. They knocked down "ties", "frontier models read past the order" and "emotion is mostly overconfidence", and the story's chapter 13 records each correction.
- **No fresh flipped pairs remain in Circa.** So the flipped-meaning result stays exploratory, and confirming it needs new pairs rated by people (T-095). The outside review's advice is to narrow the paper to the order and perspective findings and pause the big model run until the analysis is fixed and the protocol frozen.

## What is real and what is a placeholder

Everything under `results/` comes from real model answers scored against real reader votes, except where a file says otherwise. The pieces built on 18 December to carry the study to a paper hold placeholder numbers wherever the real run hasn't happened yet. Each one says **STUB** in its code, its file names, a `"stub": true` field and every line it draws, and no stub reaches `results/runs`, `results/diagnostics` or a claim.

| Piece | What it is | What is still placeholder |
| --- | --- | --- |
| `stats.py` | Paired differences, Holm correction, rank ranges, equivalence checks and minimum meaningful differences | Tested on simulated data only |
| `analysis_v3.py` and `paper/` | The analysis for version 3 and a full paper draft built from the run files, 246 numbers filled from real results | 64 numbers waiting on runs that haven't happened, each shown as PENDING |
| `docs/protocol-v3.md` | The frozen protocol for the full lineup | A draft awaiting the owner's approval |
| `writer_eval.py` | The model test on the owner's writer-game replies | Runs on STUB answers until the owner approves a paid test |
| `exposure.py` | Memorisation probes for Circa and CEI | Prompt plans and scorers only, exercised on STUB answers |
| `study/` | The kit for the human-rated reluctant-yes study, Path H | Consent, listing and form are drafts needing an ethics review |

The setup guide and the test workflow on GitHub are real and finished.

## Finish and score the rest of the lineup

On the afternoon of 18 December ten more models from the draft lineup ran (story chapter 16). Eight finished everything. GLM-5.3 Flash still needs sarcasm, Mistral Large 4 needs emotions, sarcasm and the listener wording, and none of the ten is scored yet, because the old laptop's datasets were removed first. Their raw answers are saved in `private-data/runs/round5` as they arrive, and the runner resumes from whatever is saved, never paying twice for an answer. To finish any that didn't complete, put the raw runs back in the workspace as step 9 of the setup guide says, including `round5`, copy `runners/lineup.py` and `runners/lineup_aggregate.py` into `../../work`, re-enter the keys, and run these from `../../work` with the checkout on `PYTHONPATH`. The first finishes each model's four tests, the second its listener wording, and the third scores everything into `results/`.

```sh
python3.12 lineup.py main pairs,contrast,cei,csc 0 sol62 luna6 sonnet55 haiku55 hydrogen kimi31 glm53flash glm54 mistral4 muse
INVALID_STOP=1.0 python3.12 lineup.py listener-shuffled cei 0 sol62 luna6 sonnet55 haiku55 hydrogen kimi31 glm53flash glm54 mistral4 muse
python3.12 lineup_aggregate.py ../outputs/subtext-bench/results
```

Each needs `W`, `TSV` and `CSC` set as the top of `lineup.py` says. Run the three Ollama models, glm54, mistral4 and muse, one at a time, since Ollama refuses too many requests at once. Qwen3.6 35B was skipped because Sail serves it only as background jobs.

## Waiting on the owner

These are decisions only the owner can make. Each has a recommendation in its ticket.

| Decision | Ticket | When it matters |
| --- | --- | --- |
| Call settings, flip-set growth, Claude Fable 5.2 in the lineup, the PDF route, a review calendar and how to timestamp the freeze | T-014 | Before the protocol freeze, which should land by Friday 8 January 2027 |
| Approve the frozen protocol, version 3 ([draft](protocol-v3.md)) | T-036, gate G14 | Before the main run |
| Send the drafted emails about Circa's licence and Sarcasm-Friends | T-015 | Before the preprint |
| Give Path H, the new reluctant-yes set, a go and a ceiling | T-075, gate H1 | Any time. Its ethics review alone can take weeks |
| Keep writing in the writer game, 40 replies for the pilot | T-108 | Any time, about 20 to 25 minutes |
| Approve the first model test on those replies | T-109 | After the 40 replies |

## Dates that don't move

- **14 January 2027.** OpenAI shuts down GPT-4.1 mini, GPT-4o and GPT-4o mini.
- **22 January 2027.** Anthropic shuts down Claude Opus 4.5.
- Gate G11 in the tickets says what happens if the freeze slips past 8 January. Those four models run the latest draft on 9 January, labelled as collected before the freeze.

## Money

About $63.77 has been spent, priced at listed rates, after correcting Claude Fable 5.2 to its listed $8 and $40 per million tokens. That is $9.15 before 18 December's afternoon, $12.89 for the afternoon round, $0.92 for the two model reviewers, $3.44 for the same-day listener check, $4.93 for the frontier repeat and fixed-order check, $18.46 for the settings bridge, and $13.98 for the rest of the lineup. The owner lifted the $100 cap on 18 December. Every round still keeps a ledger in `private-data/runs`, and the story's ledger has the running total.

## Next work, in order

1. **Rebuild on the new laptop** with the setup guide and confirm the tests pass.
2. **Read [the outside review](reviews/2026-12-18-outside-review.md)** and the story's chapter 13, and settle each point.
3. **Finish the analysis code** (T-033), the reporting fixes (T-113) and the stronger yardsticks (T-114). Send the email to CEI's authors (T-111).
4. **Answer the owner decisions** in T-014 and the new ones on the dashboard, then approve or change the draft protocol, version 3, so the freeze lands by 8 January.
5. **Decide on fresh human-rated question swaps** (T-095), the only way left to confirm the flipped-meaning result.
6. **Run the main lineup** (T-038 to T-044) under the frozen protocol, with the four retiring models first, then the frozen analysis and the paper draft (T-045 onward). The STUB rows disappear as real run files arrive.
7. **In parallel, Path H.** Play 40 writer-game replies (T-108), then approve the first model test on them (T-109), and decide whether the reluctant-yes study goes ahead (T-075).

## Where everything lives

| What | Where |
| --- | --- |
| Plan of record | [TICKETS.md](../TICKETS.md) |
| What happened and why | [docs/research-story.md](research-story.md) |
| Rules written before results | [docs/followup-protocol.md](followup-protocol.md) |
| Prior work behind each method | [docs/precedents.md](precedents.md) |
| Saved scores, one file per run | `results/runs/` |
| Order and wording checks | `results/diagnostics/` |
| The dashboard | `python3.12 dashboard.py`, then http://127.0.0.1:8765 |
| The writer game | `python3.12 writer_game.py`, after `python3.12 writer_sync.py restore` |
| Raw model answers and the owner's replies | `private-data/`, public by the owner's choice since 18 December |
| The scripts that called the providers | `runners/` |
