# Resume Subtext Bench here

**Branch `study/circa-context` · 17 December 2026 · private.** Read this first. Update it after each meaningful change and before switching tools. Baseline `a9fc7ae` and protocol freeze `c6c4e50` are in this history. The old [handoff](HANDOFF.md) records the start. Its plan to begin testing has been superseded.

## Purpose and evidence

Can models tell when earlier information changes how people read an ordinary message, and when to leave their reading alone? The cake example and “whatever” were starting points. [Scope](docs/scope.md) covers indirect meaning, social pressure, relationship cues, sarcasm and emotion inference. [Psychological design](docs/constructs.md) separates inferred emotion, observed reader votes, writer reports and usefulness of the next reply. No overall EQ score, participant collection or claim of mind reading. The proposed willingness and reply studies still lack independent ratings.

## Current checkpoint

- The original five public-data commands matched archived output exactly. Python 3.12.14 and Inspect 0.3.298 ran all 52 original tests, the fictional 0.445 demonstration, a saved 100-row always-yes Circa log scoring 1.064 and the export test.
- [Frozen protocol](docs/pilot-protocol.md) and [task manifest](study.toml) specify the samples and scores. [Controls and portability](docs/comparison.md) gives reference hashes. Three independent reviews checked methods, sample overlap and comparable benchmarks. [Source register](SOURCES.md) is generated.
- Four hosted systems passed development with version 2. The earlier prompt failed on the first response from two systems due to Markdown fences. The local 0.6B model failed all 100 original strict forecasts. Keep these format checks separate from the two local MLX models’ forced-letter diagnostics. Do not count practice items as fresh evaluation.
- As of this checkpoint model collection is underway. Score the existing private responses first. Never submit a batch again merely because the current checkout lacks logs. Completion requires matching every planned prompt key and keeping all malformed outputs.

## Resume on this Mac

The branch is checked out at `outputs/subtext-bench` relative to the session root. Run commands below from the checkout. The adjacent `../../work` directory is private scratch space, outside Git. It contains isolated `venv` (Inspect) and `mlx` environments, `cei/` (five pinned CSVs), `repro/` (hashes and tables), `hosted/` (append-only attempt records, one file per service and task), `logs/` (local diagnostics) and `progress.txt`. Circa and CSC are in Downloads. No provider secrets belong in this tree or in conversations.

```sh
git status -sb
git log -4 --oneline
python3.12 check_project.py
python3.12 -B -m unittest -q
../../work/venv/bin/python -B -m unittest -q
PYTHONPATH=. python3.12 ../../work/check.py
```

For another machine, obtain the exact sources in [study.toml](study.toml), check file hashes with [study_cases.py](study_cases.py), and run the [synthetic fixture](conformance.toml) through `python3 -B -m unittest test_forecast test_external`. [External exchange](external.py) writes only prompt and opaque hash. Send only the prompt field. Return one hash and raw text per distinct request. Keep source files, logs and predictions private. [Benchmark review](docs/comparison.md) distinguishes generation from multiple choice.

## Remaining work at this checkpoint

Verify coverage and costs, grade all complete runs, compare answer-only and full forecasts within each outcome, include matched uncertainty and format sensitivity, and create the visual report. Update this file, the top of README and the source index. Avoid force pushes, new user studies or visibility changes. For a new paid experiment obtain an explicit scope and limit. The current pilot uses small models and public research text only.

**Collection checkpoint.** All hosted main sets returned, 6,832 unique-prompt responses across four systems plus four original format checks. Nine failed transport attempts were retried. A separate [contrast challenge](docs/pilot-protocol.md#exploratory-contrast-challenge) is frozen for 200 more full prompts per service. Its two screening votes must never enter scoring. The run records are private. Keep the original and enriched samples separate.

**Scoring checkpoint.** All five hosted tasks are complete, including the challenge. Read [results](docs/results.md) before designing further work. Use `python3.12 grade.py pairs "$HOME/Downloads/circa-data.tsv" ../../work/normalized/openai-pairs.jsonl` for an offline replay. Replace the task, input and responses together. The normalized private files contain only prompt hashes and raw answers. No further generation is needed to reproduce hosted scores here. [Writing](docs/writing.md) and [figure guidance](docs/figures.md) capture reviewer decisions.

**Diagnostics complete.** No model requests remain. [Run history](docs/run-history.md) accounts for 7,776 returns and nine failed attempts. The task-specific results, ancillary controls and draft text are ready for review. Keep chargeable requests off when regenerating figures or analyzing existing data. The `../../work/build.py` and `../../work/extras.py` scripts on the original machine verify private logs and regenerate local aggregates without contacting providers.
