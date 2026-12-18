# Repository map

This page lists every file and folder in Subtext Bench, says in one line what each one is, whether it holds real work or a placeholder, and what reads or writes it. It is for a reviewing model or the owner on a new laptop. It describes the private branch `study/circa-context` as it stood at about 10:30 on 18 December 2026, Pacific time.

## What the status words mean

- **Real** means finished code with tests, or results built from real model answers scored against real reader votes.
- **STUB** means invented placeholder numbers, answers or ratings that stand in until a real run replaces them. Each STUB says so in its code, its file names, a `"stub": true` field and every line it prints, and none reaches `results/runs`, `results/diagnostics` or a claim.
- **DRAFT** means written and waiting on the owner's approval, an outside check or an ethics review.
- **History** means kept for the record after a newer page or plan replaced it.
- **On hold** means part of the first reader-study design from 17 December, deferred while the study uses public data only.

## Updated on the evening of 18 December

Everything the first version of this map listed as still being written has since been committed. That covers the draft analysis and paper, which were then repaired with every test running, the outside review in [docs/reviews](reviews/2026-12-18-outside-review.md), the repeat and reversed-order check, and the outside skeptic check. The results and private data tables below list the files added since.

## How data flows

The public datasets never enter the repository. Raw model answers live in a private workspace beside the checkout, with a saved copy in `private-data/`. Only aggregate scores reach `results/`, and everything people look at is built from `results/`.

```text
Public datasets, downloaded outside the repo
  (Circa and CSC hashes in docs/data-card.md, CEI hashes pinned in study_cases.py)
  Circa TSV (indirect answers)   CEI CSVs (emotions)   CSC CSV (sarcasm)
        |
        v
study_cases.py, contrast.py, answer_order.py, order_subset.py, emotion_design.py
  build the rows each test asks about and pick one balanced answer order per unit,
  out of 16 for the eight-answer tests and 2 for sarcasm's yes or no
        |
        +------------------------------+
        |                              |
        v                              v
runners/frontier.py, lineup.py,    references.py, circa_baseline.py
older.py, second.py, ...           yardsticks that call no model
  call the providers                   |
        |                              v
        v                          results/references.json
private workspace ../../work/roundN/*.jsonl
  (saved copy in private-data/runs)
        |
        v
runners/*_aggregate.py and runners/position_lean.py, scoring with grade.py
        |
        +--> results/runs/*.json          one aggregate file per run and test
        +--> results/diagnostics/*.json   order and wording checks

First pilot only
  private pack.py --> results/pilot.json --> figure.py --> results/reversals.png

Written by hand at each checkpoint
  results/status.json (roadmap, open checks, budget)

Everything in results/ then feeds
  dashboard.py + dashboard.html       --> local explainer at http://127.0.0.1:8765
  report.py + report-template.html    --> offline report of the first pilot
  analysis_v3.py + stats.py           --> paper/tables, paper/figures, paper/numbers.json
                                          (refuses STUB files, shows PENDING for numbers no run has made yet,
                                          and also reads the lineup table in docs/protocol-v3.md)
  paper/render.py                     --> paper/paper.rendered.md, the draft with its numbers filled in

Writer game (Path H)
  writer_scenarios.json --> writer_game.py + writer_game.html --> ../../work/human/writer.jsonl
  writer_sync.py save/restore <--> private-data/writer/writer.jsonl
  writer_eval.py scores model answers on those replies, STUB until a paid test is approved
```

## Start here

| File | What it is | Status | Reads or writes it |
| --- | --- | --- | --- |
| [docs/handoff.md](handoff.md) | Where the study stands, what is real and what is a placeholder, and what waits on the owner | Real, newest summary, though its list of checks still being scored predates the shuffled results that landed at 10:19 | Written by sessions at handover |
| [docs/review-prompt.md](review-prompt.md) | The prompt the owner gives an outside model to review the whole study | Real | Copied into another model's session |
| [CONTEXT.md](../CONTEXT.md) | Running status and the next reproducible commands | Real, last checkpoint early on 18 December, so older than the handoff | Updated at each checkpoint |
| [TICKETS.md](../TICKETS.md) | The plan of record to the paper, with Path P (public tests) and Path H (reluctant-yes set), decision gates and budget | Real | Updated as work lands |
| [docs/research-story.md](research-story.md) | Dated story of what was expected, found and changed, with a spending ledger | Real | Appended at each checkpoint |
| [docs/setup-new-machine.md](setup-new-machine.md) | Step-by-step rebuild on a new Mac, including restoring the private workspace | Real, still being edited | Read by the owner |
| [README.md](../README.md) | Front page with quick commands and the writer game | Real, though its headline still describes the first pilot of 17 December | Read by people |
| [AGENTS.md](../AGENTS.md) | The working rhythm for every session and the checks to run before a commit | Real | Read by every agent |
| [CLAUDE.md](../CLAUDE.md) | One line that loads AGENTS.md into Claude Code | Real | Read by Claude Code |
| [HANDOFF.md](../HANDOFF.md) | The first handoff from the Codex sessions on 17 December | History | Superseded by CONTEXT.md and the handoff |
| [docs/README.md](README.md) | Short pointer into the research notes | Real | Read by people |
| [SOURCES.md](../SOURCES.md) | Every web address the docs cite, grouped by the page that cites it | Real, generated | Written by `check_project.py --write` |
| [subtext_demo.py](../subtext_demo.py) | A no-key walkthrough and quiz on invented votes, mean loss 0.445 | Real, fictional data | Run by hand, tested by `test_subtext.py` |

## The tests and data

The four public tests are Circa indirect answers (`pairs`, 200 rows), the flipped-meaning set built from Circa (`contrast`, 200 rows), CEI emotions (`cei`, 300 scenarios) and CSC sarcasm (`csc`, 256 replies). A fifth set, `smoke`, is a 100-row Circa practice check. The datasets themselves sit outside the repository.

| File | What it is | Status | Reads or writes it |
| --- | --- | --- | --- |
| [study_cases.py](../study_cases.py) | Builds the rows of each test from the downloaded datasets and checks their counts | Real | Imported by nearly every runner, scorer and test |
| [forecast_task.py](../forecast_task.py) | The prompt each model sees and the strict format of its answer | Real | Imported by runners, `grade.py` and `external.py` |
| [public_circa.py](../public_circa.py) | Reads the Circa file and summarises reader agreement | Real | Imported by the Circa builders and `references.py` |
| [public_csc.py](../public_csc.py) | Reads the CSC sarcasm file and summarises writer and observer ratings | Real | Imported by `study_cases.py` |
| [circa_pairs.py](../circa_pairs.py) | Picks same-reply pairs without looking at the votes | Real | Imported by `circa_task.py` and `contrast.py` |
| [contrast.py](../contrast.py) | The flipped-meaning set, where two votes pick each row and the other three score it | Real | Imported by `study_cases.py` and `order_subset.py` |
| [circa_task.py](../circa_task.py) | Scores an eight-way Circa forecast and defines the Circa task for Inspect | Real | Imported by the builders and tests |
| [answer_order.py](../answer_order.py) | The 16 balanced answer orders and how each is undone before scoring | Real | Imported by runners and `analysis_v3.py` |
| [order_subset.py](../order_subset.py) | A vote-blind subset asked twice more, once as is and once with the list reversed | Real | Imported by `runners/lineup.py` and its scorer |
| [emotion_design.py](../emotion_design.py) | The speaker or listener, guidance and format controls for the emotion retest | Real | Imported by `runners/second.py` and `runners/lineup.py` |
| [diagnostics.py](../diagnostics.py) | A small control set built after the first pilot | Real | Imported by `answer_order.py` and tests |
| [study.toml](../study.toml) | Machine-readable manifest of the first pilot's tasks and its four model ids | Real | Read by `external.py` and `test_report.py` |
| [conformance.toml](../conformance.toml) | An answer key with invented forecasts for checking a port to another harness | Real, invented values | Read by `test_forecast.py` |

## Scoring code

| File | What it is | Status | Reads or writes it |
| --- | --- | --- | --- |
| [grade.py](../grade.py) | The scorer. Multiclass Brier loss per row, pair checks and bootstrap intervals, replayed from saved answers | Real | Imported by every aggregate runner, `references.py`, `stats.py` and `analysis_v3.py` |
| [references.py](../references.py) | Yardsticks that use no language model, such as even split, usual mix, type mix, situation rate and the word counter | Real | Writes [results/references.json](../results/references.json) with `--write` |
| [circa_baseline.py](../circa_baseline.py) | The naive Bayes word counter that sees only the reply, held out by setting | Real | Imported by `references.py`, `contrast.py` and `writer_eval.py` |
| [circa_audit.py](../circa_audit.py) | Recreates the Circa replication audit and prints aggregates only | Real | Run by hand, see [the audit](replication-audit.md) |
| [stats.py](../stats.py) | Paired differences, Holm correction, rank ranges, equivalence checks, power and minimum meaningful differences | Real code, tested on simulated data only, still being edited | Imported by `analysis_v3.py` |

## Model runners

These scripts called the providers. They ran from the private workspace beside the checkout with this repository on the Python path. Keys sit in an owner-only file outside the repository and are never printed. [runners/README.md](../runners/README.md) has the same list.

| File | What it is | Status | Reads or writes it |
| --- | --- | --- | --- |
| [runners/service.py](../runners/service.py), [batches.py](../runners/batches.py), [launch.py](../runners/launch.py) | The first pilot's four hosted models | Real, finished | Wrote the private `hosted` records |
| [runners/second.py](../runners/second.py) | GPT-6.3 Astra and Claude Opus 5.5 on the emotion test | Real, finished | Wrote the private `round2` records |
| [runners/older.py](../runners/older.py) | GPT-4o mini, GPT-4o and Claude Opus 4.5 on the first pilot's settings | Real, finished | Wrote the private `round3` records |
| [runners/frontier.py](../runners/frontier.py) | The frontier check with shuffled answer orders, with a $15 ledger and a stop file | Real, finished | Wrote the private `round4` records |
| [runners/lineup.py](../runners/lineup.py) | Shuffled reruns of every model, the repeat and reversed subset and the wording check, with a $20 ledger | Real, the repeat and reversed subset not yet scored into the repository | Wrote the private `round5` records |
| [runners/skeptic.py](../runners/skeptic.py) | Sends the claims, as aggregate numbers only, to a GPT and a Gemini model to try to refute them | Real code, not yet run on 18 December | Will write replies to the private `round5/skeptic` folder, spending from the same $20 ledger |
| [runners/round2_aggregate.py](../runners/round2_aggregate.py) | Scores the newer emotion models | Real | Wrote `results/runs/2026-12-17-strong-emotion.json` |
| [runners/older_aggregate.py](../runners/older_aggregate.py) | Scores the older hosted models and the local letter-scored models | Real | Wrote `results/runs/2026-12-18-older-*` and `-letters-*` |
| [runners/frontier_aggregate.py](../runners/frontier_aggregate.py) | Scores the frontier check | Real | Wrote `results/runs/2026-12-18-frontier-*` |
| [runners/lineup_aggregate.py](../runners/lineup_aggregate.py) | Scores the shuffled reruns and the order and wording checks | Real | Wrote the four `results/runs/2026-12-18-shuffled-*` files and the `-order-bridge` and `-listener` diagnostics. Its `-order-subset` diagnostic was not yet in the checkout |
| [runners/position_lean.py](../runners/position_lean.py) | Checks saved shuffled prompts against their stored orders and measures each model's lean toward a listed slot | Real | Wrote `results/diagnostics/2026-12-18-position-lean.json` |
| [runners/access.py](../runners/access.py), [keys.py](../runners/keys.py), [add_key.py](../runners/add_key.py) | Provider access and hidden key entry | Real | Read and write the key file outside the repo |
| [runners/get_model.py](../runners/get_model.py) | Downloads one approved local model at a pinned revision and checks every file's hash | Real | Run by hand |
| [local_probe.py](../local_probe.py) | Scores small local models on this Mac by answer-letter probability, a proxy kept in its own table | Real | Imported by `grade.py`, wrote the letter scores behind the `letters` runs |
| [external.py](../external.py) | Imports and exports answers as JSON lines for another evaluation harness | Real | Imported by runners, `grade.py` and `writer_eval.py` |
| [tasks.py](../tasks.py) | Inspect AI tasks, one fictional example by default | Real | Run with Inspect, tested by `test_subtext.py` |
| [inspect_export.py](../inspect_export.py) | Pulls one saved Inspect log into a results file | Real | Imported by `tasks.py` and `analysis.py` |
| [requirements.txt](../requirements.txt) | The one optional package, Inspect AI 0.3.298 | Real | Read by `pip` |

## Results files

Everything here is aggregate scores only, never a dataset row, a prompt or a single answer. [.gitignore](../.gitignore) lets only these JSON files into git.

| File | What it holds | Status | Written by |
| --- | --- | --- | --- |
| [results/pilot.json](../results/pilot.json) | The first pilot, four hosted models with a fixed answer order, 956 scored texts | Real, fixed-order tables are now history | The private `pack.py` |
| [results/references.json](../results/references.json) | Every yardstick's loss on the same rows each test scores | Real | `references.py --write` |
| [results/status.json](../results/status.json) | Roadmap steps, open checks and the budget the dashboard shows | Real, kept by hand | Sessions at each checkpoint |
| [results/reversals.png](../results/reversals.png) | The first pilot's flipped-pair chart on the front page | Real | `figure.py` |
| [2026-12-17-strong-emotion.json](../results/runs/2026-12-17-strong-emotion.json) | GPT-6.3 Astra and Claude Opus 5.5 on emotions | Real | `runners/round2_aggregate.py` |
| [2026-12-18-frontier-pairs.json](../results/runs/2026-12-18-frontier-pairs.json) | Four frontier models plus Claude Haiku 4.5 on indirect answers, shuffled orders | Real | `runners/frontier_aggregate.py` |
| [2026-12-18-frontier-contrast.json](../results/runs/2026-12-18-frontier-contrast.json) | The same five models on the flipped-meaning set | Real | `runners/frontier_aggregate.py` |
| [older-smoke](../results/runs/2026-12-18-older-smoke.json), [older-pairs](../results/runs/2026-12-18-older-pairs.json), [older-contrast](../results/runs/2026-12-18-older-contrast.json), [older-cei](../results/runs/2026-12-18-older-cei.json), [older-csc](../results/runs/2026-12-18-older-csc.json) | GPT-4o mini, GPT-4o and Claude Opus 4.5 on the first pilot's fixed order | Real, history now that the shuffled reruns have landed | `runners/older_aggregate.py` |
| [letters-smoke](../results/runs/2026-12-18-letters-smoke.json), [letters-pairs](../results/runs/2026-12-18-letters-pairs.json), [letters-contrast](../results/runs/2026-12-18-letters-contrast.json), [letters-cei](../results/runs/2026-12-18-letters-cei.json), [letters-csc](../results/runs/2026-12-18-letters-csc.json) | GPT-2 and Mistral 7B scored by answer letter, never ranked with direct forecasts | Real | `runners/older_aggregate.py` |
| [shuffled-pairs](../results/runs/2026-12-18-shuffled-pairs.json), [shuffled-contrast](../results/runs/2026-12-18-shuffled-contrast.json), [shuffled-cei](../results/runs/2026-12-18-shuffled-cei.json), [shuffled-csc](../results/runs/2026-12-18-shuffled-csc.json) | All 11 models with balanced shuffled answer orders on each public test, each beside the yardsticks it has to beat | Real | `runners/lineup_aggregate.py` |
| [2026-12-18-position-lean.json](../results/diagnostics/2026-12-18-position-lean.json) | How much probability each of 11 models puts on each listed slot, against the readers | Real | `runners/position_lean.py` |
| [2026-12-18-order-bridge.json](../results/diagnostics/2026-12-18-order-bridge.json) | Each of the seven models first run in a fixed order, its shuffled score minus its fixed-order score on the same items, under gate G5 | Real | `runners/lineup_aggregate.py` |
| [2026-12-18-listener.json](../results/diagnostics/2026-12-18-listener.json) | GPT-4.1 mini, Claude Haiku 4.5, GPT-6.3 Astra and Claude Opus 5.5 on all 300 emotion scenarios with "speaker" changed to "listener", in the fixed order, against their speaker answers from a day earlier, under gate G6 | Real | `runners/lineup_aggregate.py` |
| [2026-12-18-listener-same-day.json](../results/diagnostics/2026-12-18-listener-same-day.json) | All 11 models with the listener wording in the morning's shuffled orders, against their own shuffled speaker answers from the same day | Real | `runners/lineup_aggregate.py` |
| [2026-12-18-order-subset.json](../results/diagnostics/2026-12-18-order-subset.json) | All 11 models on the 224-item subset asked again in the fixed order and with the list reversed | Real | `runners/lineup_aggregate.py` |
| [2026-12-18-frontier-order.json](../results/diagnostics/2026-12-18-frontier-order.json) | The four frontier models asked the subset a second time, and the Circa tests in the fixed order (T-112) | Real | `runners/lineup_aggregate.py` |
| `2026-12-18-settings-bridge.json` | Claude Opus 4.5 and Claude Haiku 4.5 with thinking off at two settings and with thinking on, under gate G8 (T-026). Lands when that run finishes | Real | `runners/lineup_aggregate.py` |

## Dashboard and report

| File | What it is | Status | Reads or writes it |
| --- | --- | --- | --- |
| [dashboard.py](../dashboard.py) | Serves the explainer on port 8765 and redraws within seconds of a new results file, or `--build` writes one offline copy | Real | Reads `results/pilot.json`, `results/runs`, `results/diagnostics`, `results/references.json` and `results/status.json` |
| [dashboard.html](../dashboard.html) | The ten-chapter explainer page | Real | Served by `dashboard.py`, checked by `test_dashboard.py` |
| [report.py](../report.py) | Builds an offline report of the first pilot | Real | Reads `results/pilot.json` and `report-template.html` |
| [report-template.html](../report-template.html) | The report's page | Real | Read by `report.py` |
| [figure.py](../figure.py) | Redraws the flipped-pair chart with Matplotlib | Real | Reads `results/pilot.json`, writes the chart to the path given, saved as `results/reversals.png` |

## Writer game

The owner answers invented texting situations in an assigned stance, such as a reluctant yes or a dodge, then labels what their reply meant. Those labels are the answer key, following the writer-intent design of iSarcasm.

| File | What it is | Status | Reads or writes it |
| --- | --- | --- | --- |
| [docs/writer-game.md](writer-game.md) | The game's protocol and the planned model test | Real | Read by people and `writer_eval.py`'s design |
| [writer_game.py](../writer_game.py) | Serves the game locally on port 8770 and appends each reply to a private file outside git | Real | Reads `writer_scenarios.json`, writes `../../work/human/writer.jsonl` |
| [writer_game.html](../writer_game.html) | The game's page | Real | Served by `writer_game.py` |
| [writer_scenarios.json](../writer_scenarios.json) | 120 invented situations, written by a Claude model | Real, invented | Read by `writer_game.py` |
| [writer_sync.py](../writer_sync.py) | Copies replies between the private file and the saved copy in this repo, never dropping one | Real | Reads and writes `private-data/writer/writer.jsonl` |
| [writer_eval.py](../writer_eval.py) | The model test on the owner's replies, with yardsticks | Real code, STUB answers until the owner approves a paid test, still being edited | Reads the replies, imports `writer_game.py` and `references.py` |
| [docs/images/writer-game.webp](images/writer-game.webp) | Screenshot of the game on the front page | Real | Shown in the README |

## Docs by question

### What is the study asking?

| Doc | What it answers | Status |
| --- | --- | --- |
| [scope.md](scope.md) | What reading between the lines covers, from refusals to teasing | Real |
| [constructs.md](constructs.md) | What the results can and can't support, and what counts as reading subtext | Real |
| [situations.md](situations.md) | Twelve invented situations that explain the contrasts | Real, invented examples |
| [related-work.md](related-work.md) | Short overview of the closest prior work on a reluctant yes | Real, from the first plan |

### What have others built, and what backs each method?

| Doc | What it answers | Status |
| --- | --- | --- |
| [benchmark-landscape.md](benchmark-landscape.md) | Whether full benchmarks like this one exist, what open source emotional intelligence benchmarks look like, and whether this one is built right | Real, not yet committed |
| [precedents.md](precedents.md) | Each method choice set against prior work for and against it | Real, no row yet checked by a skeptic who opened every source |
| [evidence-eq.md](evidence-eq.md) | What social and emotional benchmarks measure and miss | Real |
| [evidence-pragmatics.md](evidence-pragmatics.md) | Pragmatics benchmarks and replications on indirect answers | Real |
| [evidence-human-text.md](evidence-human-text.md) | What people can hear in a text, and natural text sources | Real |
| [evidence-interaction.md](evidence-interaction.md) | Interactive tests that go from reading a text to replying well | Real |
| [workflows.md](workflows.md) | Where the project's agent skills came from | Real |

### Which data can we use?

| Doc | What it answers | Status |
| --- | --- | --- |
| [data-card.md](data-card.md) | Circa and CSC versions, hashes and use limits. CEI's hashes are pinned in `study_cases.py` and listed in the setup guide | Real |
| [corpus-sources.md](corpus-sources.md) | Where realistic texts come from and their permissions | Real |
| [public-circa.md](public-circa.md) | What Circa holds, and how few "I guess" answers it has | Real |
| [public-csc.md](public-csc.md) | Where CSC writers and observers disagree about sarcasm | Real |
| [replication-audit.md](replication-audit.md) | Whether Circa's labels reproduce and how splits leak questions | Real |
| [public-evidence.md](public-evidence.md) | Arithmetic on the original Circa paper's model ranking | Real |
| [public-baselines.md](public-baselines.md) | How far a word counter gets on the reply alone | Real |
| [public-transfer.md](public-transfer.md) | An optional transfer test on Deception in Diplomacy | DRAFT, optional |
| [next-study.md](next-study.md) | Sarcasm-Friends as a second test of changed meaning | DRAFT, permissions not yet settled |
| [new-set-sources.md](new-set-sources.md) | The plan and sources for the reluctant-yes set, Path H | DRAFT, a proposal with no source downloaded and nobody recruited |

### Which rules were fixed before the results?

| Doc | What it answers | Status |
| --- | --- | --- |
| [pilot-protocol.md](pilot-protocol.md) | The first pilot's protocol | Real |
| [comparison.md](comparison.md) | What each control can tell us, from the independent methods review | Real |
| [followup-protocol.md](followup-protocol.md) | Every pass rule since the pilot, each written before its runs were scored, except the local-model part of the older-model rule, which the research story records as written after GPT-2's letter scores existed | Real |
| [protocol-v3.md](protocol-v3.md) | The protocol for the full lineup | DRAFT with STUB lines, awaiting the owner (gate G14), still being edited |

### What came out?

| Doc | What it answers | Status |
| --- | --- | --- |
| [results.md](results.md) | The first pilot's results | Real, fixed-order tables now history |
| [run-history.md](run-history.md) | Every hosted call in the first pilot, with failures and cost | Real |
| [reproduction.md](reproduction.md) | Expected output of the five public-data commands | Real |
| [methods-audit.md](methods-audit.md) | The first methods audit before the full lineup, 47 possible problems with 36 of them rechecked by a sceptical second pass. The second audit's write-up is not in the repository yet (T-013) | Real |

### How do I run or port a model?

| Doc | What it answers | Status |
| --- | --- | --- |
| [circa-inspect.md](circa-inspect.md) | Running the public Circa task in Inspect | Real |
| [inspect-export.md](inspect-export.md) | Turning one saved Inspect run into a results file | Real |
| [portability.md](portability.md) | Moving the test to another harness with the invented answer key | Real |
| [inspect-field-guide.md](inspect-field-guide.md) | An Inspect walkthrough written before the pilot | History |
| [run-record.md](run-record.md) | How a run was to be recorded before the pilot | History |

### How did the plan get here?

| Doc | What it answers | Status |
| --- | --- | --- |
| [roadmap.md](roadmap.md) | What was worth publishing, as planned on 17 December | History |
| [decisions.md](decisions.md) | Early decisions and open questions | History |
| [standards.md](standards.md) | Reporting and release checks from the early plan | History |
| [Reading_Between_the_Lines.pdf](Reading_Between_the_Lines.pdf) | The original planning brief | History |

### The first reader-study design

| Doc | What it answers | Status |
| --- | --- | --- |
| [study-design.md](study-design.md) | A controlled pilot with 12 situations, three histories and two wordings | On hold |
| [relationships.md](relationships.md) | How to mix relationships and split the cases | On hold |
| [measurement.md](measurement.md) | What a score would mean, worked by hand | On hold |
| [preregistration.md](preregistration.md) | A draft preregistration | On hold |
| [analysis.md](analysis.md) | The paired analysis for matched readers | On hold |
| [annotation-guide.md](annotation-guide.md) | Instructions for readers | On hold |
| [collection-kit.md](collection-kit.md) | A texting exercise for two friends | On hold |
| [reply-review.md](reply-review.md) | Blind review of the next text | On hold |

The code behind that design is [pilot.py](../pilot.py), which prints fictional rating sheets, [analysis.py](../analysis.py) for the paired analysis and [review.py](../review.py) for blind reply reviews. All three are real and tested, and on hold. `pilot.py` is also imported by `tasks.py`, `diagnostics.py` and the study kit.

## The paper path

| File | What it is | Status | Reads or writes it |
| --- | --- | --- | --- |
| [docs/paper-outline.md](paper-outline.md) | The paper's sections, each framed against the yardsticks | DRAFT | Read by people |
| [docs/protocol-v3.md](protocol-v3.md) | The protocol the main run will follow | DRAFT with STUB lines, still being edited | Its lineup table is read by `analysis_v3.py` |
| [analysis_v3.py](../analysis_v3.py) | The frozen analysis, building every table, figure and cited number with its source file and field | Real code, with STUB entries shown as PENDING for every number no run has made yet, still being edited | Reads `results/`, writes `paper/tables`, `paper/figures` and `paper/numbers.json` |
| [stats.py](../stats.py) | The statistics the analysis calls | Real code, tested on simulated data. So far it touches real results only in the Holm restatement of the frontier check, table T7 | Imported by `analysis_v3.py` |
| [exposure.py](../exposure.py) | Memorisation probes for Circa and CEI and the newer-minus-older exposure contrast | Real code, run only on STUB answers so far, still being edited | Prints counts, digests and aggregates only, and writes no file in either mode |
| `paper/` | The paper draft `paper/paper.md`, whose numbers sit in double braces, `paper/render.py`, which fills them from `paper/numbers.json` and shows any number still waiting as PENDING, its check `paper/test_render.py`, and the tables and figures `analysis_v3.py` builds. The `*.json` and `*.csv` rules in .gitignore keep `paper/numbers.json` and the tables' CSV and figures' JSON copies out of git, so a fresh clone rebuilds them with `analysis_v3.py` before `paper/render.py` can fill the draft | DRAFT, not yet committed, still being written | `analysis_v3.py` writes the numbers, tables and figures, and `paper/render.py` writes the filled copy |
| [docs/writing.md](writing.md) | How to write the report and keep one claim and denominator throughout | Real | Read by people |
| [docs/figures.md](figures.md) | How the figures should read | Real | Read by people |
| [docs/roadmap-to-paper.md](roadmap-to-paper.md) | The earlier route to the paper, kept for its reasoning and budget detail | History, replaced by the tickets | Read by people |

## Path H study kit

The kit for the human-rated reluctant-yes study, tickets T-074 to T-091. Nothing in it recruits, pays or publishes. [study/README.md](../study/README.md) explains how to run it. The whole folder was still being edited on 18 December.

| File | What it is | Status | Reads or writes it |
| --- | --- | --- | --- |
| [study/README.md](../study/README.md) | What the kit holds and how to run it | DRAFT | Read by people |
| [study/consent.md](../study/consent.md) | Information sheet for readers | DRAFT, needs an ethics review | Read by people |
| [study/prolific.md](../study/prolific.md) | The Prolific listing | DRAFT, not posted | Read by people |
| [study/rating_form.html](../study/rating_form.html) | A local rating page that saves and sends nothing | DRAFT with STUB chats | Opened from disk, checked by `study/test_rating_form.py` |
| [study/ratings.py](../study/ratings.py) | Ratings format, draft exclusion rules and the readers-moved check | Real code | Reads a ratings file |
| [study/power.py](../study/power.py) | Pass chance, precision and cost for different reader and item counts | Real code, STUB inputs until the pilot | Reads a ratings file with `--from` |
| [study/stub_ratings.py](../study/stub_ratings.py) | Invented ratings in the real format | STUB generator | Prints its checks, and with `--out` writes a file whose name holds STUB anywhere except `results/` and `private-data/` |
| [study/__init__.py](../study/__init__.py) and `study/test_*.py` | Makes the folder runnable with `-m`, plus its checks | Real | Run with the rest of the tests |

## Private data

[private-data/README.md](../private-data/README.md) explains this folder. It holds the owner's own replies and every raw model answer, saved so nothing lives only on one laptop. The owner published it with the rest of the repository on 18 December 2026. An anonymised review copy leaves it out. The public datasets and the provider keys are never here.

| Folder | What it holds | Written by |
| --- | --- | --- |
| `private-data/writer/` | The owner's writer-game replies and self-labels | `writer_sync.py save` |
| `private-data/runs/hosted`, `normalized` | The first pilot's raw answers and their hash-and-text copies | The first pilot's runners |
| `private-data/runs/round2` to `round5` | Raw answers from the newer emotion models, the older models, the frontier check and the shuffled reruns, with spending ledgers. `round3/local` holds the GPT-2 and Mistral letter scores behind the `letters` runs. Every file was checked against GitHub on 18 December | `runners/second.py`, `older.py`, `frontier.py`, `lineup.py`, and `local_probe.py` for `round3/local` |
| `private-data/runs/local-letters` | Letter scores from the local models' earlier trials | `local_probe.py` |
| `private-data/audit/` | The methods audit's scripts and verified result | The audit sessions |
| `private-data/validity/` | The second audit's scripts and reports | The audit sessions |
| `private-data/audit2/` | The second audit's full scripts and its verified result, `audit2_result.json`, which the paper's lead-number intervals come from | The audit sessions |
| `private-data/scratch-2026-12-18/` | Working notes from 18 December's checks, without copies of published papers or web pages | Copied from the session's scratch folder |
| `private-data/scripts/` | The private workspace's scripts, including the early Codex ones such as `pack.py`, which built `results/pilot.json`. | Copied from the private workspace |

## CI, checks and housekeeping

| File or folder | What it is | Status | Reads or writes it |
| --- | --- | --- | --- |
| [.github/workflows/tests.yml](../.github/workflows/tests.yml) | Runs the whole offline test suite on Python 3.12 and Node 22 on every push and pull request | Real, still being edited | Run by GitHub Actions |
| [check_project.py](../check_project.py) | Checks every local link in the top-level pages, `docs/` and the project skills, and regenerates SOURCES.md | Real | Run before every commit |
| [.agents/skills/subtext-evaluate/SKILL.md](../.agents/skills/subtext-evaluate/SKILL.md) | Project skill for checking a scorer or a run | Real | Read by agents |
| [.agents/skills/subtext-evidence/SKILL.md](../.agents/skills/subtext-evidence/SKILL.md) | Project skill for reviewing a paper or dataset | Real | Read by agents |
| [.agents/skills/subtext-journal/SKILL.md](../.agents/skills/subtext-journal/SKILL.md) | Project skill for closing a checkpoint with story, tickets and a commit | Real | Read by agents |
| [.agents/skills/subtext-report/SKILL.md](../.agents/skills/subtext-report/SKILL.md) | Project skill for writing up results | Real | Read by agents |
| [.gitignore](../.gitignore) | Keeps raw data, logs and keys out, and lets in only reviewed results, the situation bank and `private-data/` | Real | Read by git |
| [.gitattributes](../.gitattributes) | Marks PDFs as binary | Real | Read by git |
| `__pycache__/` | Python's compiled files | Local only, ignored | Written by Python |

Every test runs offline on invented or simulated inputs, plus the committed aggregate results, and never reads a dataset, a raw model answer or the owner's replies.

| Test file | What it checks |
| --- | --- |
| [test_grade.py](../test_grade.py) | The scorer's invariants and the flipped-set selection |
| [test_references.py](../test_references.py) | The yardsticks on synthetic rows |
| [test_answer_order.py](../test_answer_order.py) | Balanced orders and undoing them |
| [test_order_subset.py](../test_order_subset.py) | The repeat and reversed subset |
| [test_forecast.py](../test_forecast.py) | The answer format, the invented answer key and the splits |
| [test_circa_task.py](../test_circa_task.py) | The Circa scoring pipeline |
| [test_circa_baseline.py](../test_circa_baseline.py) | The word counter baselines |
| [test_circa_audit.py](../test_circa_audit.py) | The replication audit |
| [test_public_circa.py](../test_public_circa.py) | The Circa summary |
| [test_public_csc.py](../test_public_csc.py) | The CSC summary |
| [test_emotion_design.py](../test_emotion_design.py) | The emotion controls |
| [test_external.py](../test_external.py) | The exchange with another harness |
| [test_stats.py](../test_stats.py) | `stats.py` on simulated scores with a planted truth |
| `test_analysis_v3.py` | `analysis_v3.py` on invented aggregates plus one build on the committed results, not yet committed |
| `paper/test_render.py` | `paper/render.py` on invented number files, and the draft against a build of the committed results, not yet committed |
| [test_exposure.py](../test_exposure.py) | The memorisation probes |
| [test_dashboard.py](../test_dashboard.py) | The dashboard and every results file it reads, with the page script checked by Node |
| [test_report.py](../test_report.py) | The offline report |
| [test_writer_game.py](../test_writer_game.py) | The writer game on an invented situation bank, with the page script checked by Node |
| [test_writer_eval.py](../test_writer_eval.py) | The writer test on hand-made and STUB replies |
| [test_subtext.py](../test_subtext.py) | The demo, the rating sheets and the optional Inspect tasks |
| [test_analysis.py](../test_analysis.py) | The on-hold paired analysis |
| [test_review.py](../test_review.py) | The on-hold reply review |
