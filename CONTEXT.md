# Resume Subtext Bench here

**Methods audit, older-model controls and the plan to a paper · 18 December 2026 · private branch `study/circa-context`.** Update this file at each meaningful checkpoint. Start here regardless of coding tool. The [earlier handoff](HANDOFF.md) is historical. The original pilot is complete. The user authorized stronger models on the same public material. See the [follow-up protocol](docs/followup-protocol.md) before interpreting changes. Keep credentials, prompts with source text, participant identifiers, per-item votes and raw results outside Git.

## Latest checkpoint, 18 December 2026 evening PST, the handoff

**Start with [the handoff](docs/handoff.md) on a new laptop, then [the setup guide](docs/setup-new-machine.md).** Everything that lived only on the old laptop is in `private-data/`, checked file by file against GitHub.

- **Every model rerun with shuffled orders.** Results in `results/runs/2026-12-18-shuffled-*.json`, checks in `results/diagnostics/`. The fixed order flattered all seven older models (G5, a headline). Frontier models still beat the word counter on indirect answers. Only the frontier models clearly beat it.
- **The listener finding.** Changing "speaker" to "listener" in the emotion question improved 9 of 11 models on the same day, and the four frontier models then beat the within-type mix (G6, fired and confirmed). T-111 asks CEI's authors which person readers judged.
- **Three outside reviews.** GPT-6.3 Astra and Gemini 4 Carbon rated every claim (T-107), and a second agent wrote [a full audit](docs/reviews/2026-12-18-outside-review.md). The story's chapter 13 lists every correction. No fresh flipped pairs remain in Circa, so G3 is too few and the lead question stays exploratory on public data.
- **Draft analysis and paper.** `analysis_v3.py`, `paper/`, `stats.py`, `docs/protocol-v3.md` (DRAFT), `writer_eval.py`, `exposure.py` and `study/` exist. The analysis code was finished on 18 December after a usage limit had stopped it, with the outside review's three bugs fixed and every test running (T-033).
- **Plan of record.** [The tickets](TICKETS.md), now with T-111 to T-115. The owner lifted the $100 cap. About $63.77 spent at listed prices. Frontier models' repeat noise and fixed-order run are in the story's chapter 14, and the settings bridge, where thinking turned out to carry most of the flipped-meaning gap (G8 fired), in chapter 15.
- **The rest of the lineup ran before the freeze.** Ten more models answered, eight completely, and their answers are saved but not scored. The handoff says how to finish and score them (story chapter 16).
- **Public since 18 December,** by the owner's choice, replies and raw answers included. Copies of other people's papers were removed first in `d6e27c1`, and AGENTS.md says how to read them back. `main` still holds only the original pilot.

## Checkpoint, 18 December 2026 about 01:40 PST

- **Frontier check passed, outcome A.** GPT-6.3 Astra, Gemini 4 Carbon, Claude Fable 5.2 and Claude Opus 5.5, with shuffled answer orders, beat the reply-only word counter on Circa pairs by .107 to .161 and got 40 to 43 of 46 flipped pairs both right. Rule in [the follow-up protocol](docs/followup-protocol.md), results in `results/runs/2026-12-18-frontier-*.json`, runners in `runners/`.
- **Answer order matters for small models.** Claude Haiku 4.5 fell from .516 to .671 on pairs under shuffled orders. Every fixed-order model needs a shuffled rerun before it is compared with the frontier rows.
- **Older and local controls ran.** GPT-4o mini, GPT-4o and Claude Opus 4.5 on pilot settings, and GPT-2 and Mistral 7B by answer letter, in `results/runs/2026-12-18-older-*` and `-letters-*`.
- **Plan of record.** [The tickets](TICKETS.md), with [the research story](docs/research-story.md), [the precedent map](docs/precedents.md), [both audits](docs/methods-audit.md) and [the reluctant-yes set plan](docs/new-set-sources.md). GPT-4.1 mini, GPT-4o and GPT-4o mini shut down on 14 January 2027 and Claude Opus 4.5 on 22 January.
- **Writer game.** `python3.12 writer_game.py` serves a private game where the owner writes replies in assigned stances and labels them, saved only to `../../work/human/writer.jsonl`. Protocol in [the writer game doc](docs/writer-game.md).
- **Dashboard.** `python3.12 dashboard.py` serves a ten-chapter explainer at http://127.0.0.1:8765. Spent about $9.54 of the $100 budget.
- **Rebuild yardsticks.** `python3.12 references.py ~/Downloads/circa-data.tsv ../../work/cei ~/Downloads/data_part2.csv --write`.

## What question are we answering?

Does the model change its reading when people change theirs, and stay steady when the words are sufficient? “I guess” and “whatever” were starting examples. The [scope](docs/scope.md) includes refusal, pressure, credit, teasing, understatement, sarcasm and relationship cues. Current evidence covers three particular judgments. No general EQ score. New claims about willingness, irritation and the quality of the next text still need independent ratings.

## Follow-up in progress

The initial score audit reproduced the loss from the saved responses. Retest protocol `13c5f4f`. The original interface example mentions listener and the instructions say speaker. Keep the [variant plan](docs/followup-protocol.md) distinct from the original scores. The follow-up separates answer formatting, panel instructions, confidence and scenario-specific information. Preserve the original [pilot data](results/pilot.json). New attempts and completions live in the separate local directory `../../work/round2`. Check the files before resuming and never duplicate a completed request.

**Newer models on CEI, finished 18 December 2026.** GPT-6.3 Astra (`gpt-6.3-astra`, reasoning effort low) and Claude Opus 5.5 (`claude-opus-5-5`, effort low) returned all 300 unchanged full-context forecasts for $1.18. Both lost to the even split (.875), at 1.010 and .937 with invalid answers charged 2. Opus had four invalid answers. On the 290 scenarios valid for all six systems, one blend weight toward uniform shared by all six systems, fitted on four subtypes and scored on the fifth, put every system between .858 and .869. None beat the leave-one-scenario-out vote-share prior (.854 on those rows). Per-system weights give nearly the same range, .857 to .869. The emotion task as scored mostly separates confidence, and the systems add little beyond the base rate of each emotion. The pilot four ran with reasoning off at temperature zero, so these two are not strictly comparable. The aggregates are in [the run file](results/runs/2026-12-17-strong-emotion.json), built by `../../work/round2_aggregate.py`. The speaker versus listener, guidance and format arms in `emotion_design.py` have not been run.

**Dashboard.** `python3 dashboard.py` serves a plain-language view of every saved run at http://127.0.0.1:8765 and redraws when results change. Each later run adds one aggregate-only file to `results/runs/` with the fields `dashboard.py` checks. The roadmap and open checks it shows come from [the status file](results/status.json). Update that file whenever a step or check changes.

**Methods audit, 18 December 2026.** A first pass listed 47 possible problems and a second pass reran 36 of them. None of those is critical, though the audit confirms the earlier critical issue that the raw emotion score mostly rewards cautious betting. The saved scores reproduce and the models do read the text, but the charts lack yardsticks. On three of four tests a forecast that never reads the item matches or beats most models, and a word counter that sees only the reply beats three of the four pilot models on indirect answers, so every claim has to be framed against references. Emotion becomes a diagnostic, not a ranking test. The label mix within each subtype (.834) beats every model, though each model blended toward it adds a small real gain. "None beats the usual mix" holds only for models blended toward an even split. Blended like for like, Haiku, Gemma, Astra and Opus beat the .854 mix. With 15 to 20 models only gaps of about .07 on emotions and .14 on indirect answers are reliable, so results will show rank ranges. Read the [methods audit](docs/methods-audit.md), the [roadmap to the paper](docs/roadmap-to-paper.md) and the [paper outline](docs/paper-outline.md). The audit's scripts and verified result are kept in `../../work/audit`.

**Older models running now.** GPT-4o mini, GPT-4o and Claude Opus 4.5 are running on the unchanged pilot settings as controls. GPT-2 and Mistral 7B Instruct are being scored locally by letter probabilities for a separate table. Their records land in `../../work/round3`, under the rules written before the runs in the [follow-up protocol](docs/followup-protocol.md). Leave running batches alone and read every row against the free references.

## Original pilot

- [Results](docs/results.md) and [aggregate snapshot](results/pilot.json) cover four hosted systems, 956 scored texts and 3,524 judgments. Practice examples are separate. All systems benefited from seeing the question. Adding the setting clearly helped none of them, and DeepSeek narrowly lost. In 46 confirmed yes/no reversals, top choices got both questions right only 13–19 times. All four overestimated support for their most probable emotion on CEI. No declaration of a winner.
- [Run history](docs/run-history.md) accounts for 7,776 successful hosted responses and nine failed transport attempts, roughly $0.81 at measured token counts and listed rates. Provider calls are finished. Two separate local MLX letter diagnostics are unsuitable for the generated-forecast table. No new human judgments were solicited.
- [Manifest](study.toml), [protocol](docs/pilot-protocol.md) and [independent checks](docs/comparison.md) define what to reproduce. Baseline `a9fc7ae`, primary protocol `c6c4e50`, enriched challenge `7694e3a`, model scores `629309f`. The primary sample never selected on votes. The exploratory challenge selected on two votes per row and used only the other three for scores. Never pool the samples.
- All five original public-data commands matched archived output. Python 3.12.14 with Inspect 0.3.298 verified the fictional 0.445 example, a 100-row always-yes mock log scoring 1.064 and log export. Hosted version 2 used direct API requests. A second evaluation framework can import the same outputs without recontacting providers.
- [Psychological design](docs/constructs.md), [writing guide](docs/writing.md), [figure guidance](docs/figures.md), [decision history](docs/decisions.md) and [generated source index](SOURCES.md) hold the research context. AI agents implemented and reviewed the pilot. A human scientific review is still needed before submission.

**Verification checkpoint.** The clean package regenerated the offline report byte for byte. 68 tests passed with Inspect. Without it, 64 passed and four optional checks skipped. The six sections and the fictional chat controls were tested in a browser. The original branch on GitHub remains private. [Figure source](figure.py) recreates the [confirmed-pair plot](results/reversals.png) using Matplotlib. The figure counts every confirmed pair, including the invalid Gemma forecast as a miss.

## Anywhere, offline

Check out this branch from the repository. From its root, use Python 3.11 or newer. This rebuild uses the reviewed aggregates, with no private source data, dependencies or credentials.

```sh
git status -sb
git log -5 --oneline
python3 check_project.py
python3 -B -m unittest -q
python3 report.py subtext-report.html
```

Optional Inspect tests skip without [requirements.txt](requirements.txt). To port the task, use [the exchange guide](docs/portability.md) and [synthetic fixture](conformance.toml) before generating anything. Updating linked Markdown requires `python3 check_project.py --write`. Update the source index, check the exact staged diff and commit only reviewed, non-sensitive artifacts.

## Original Mac only

The checkout is `outputs/subtext-bench` relative to this session. The separate `../../work` directory has isolated `venv` (Inspect) and `mlx` environments, verified model weights, `cei/` (five pinned CSVs), `repro/` (tables), `hosted/` (attempt records), `normalized/` (hash and raw text only), and `logs/` (local diagnostics). The public Circa and CSC files are in Downloads. Saved provider credentials are outside the checkout. Never display them. Scripts for collection must not be used to replay.

```sh
../../work/venv/bin/python -B -m unittest -q
python3.12 grade.py pairs "$HOME/Downloads/circa-data.tsv" ../../work/normalized/openai-pairs.jsonl
PYTHONPATH=. python3.12 ../../work/check.py
```

The original machine's `../../work/build.py` and `../../work/extras.py` verify attempts and compute private aggregates offline. `../../work/pack.py` combines them. Review all aggregate changes before replacing the versioned snapshot. No future session should rerun a batch simply because its workspace lacks private files.

## Next experiment

1. Finish the older-model controls and the 224-item repeat-and-reversed subset with GPT-4.1 mini and Haiku 4.5, before GPT-4.1 mini shuts down on 14 January 2027.
2. Make the free fixes. Put the same reference rows on every chart, rescale arithmetic slips, split tie credit, add relaxed-label counts and correct the emotion wording.
3. Write per-model call settings into study.toml, run the checks before the freeze, including the settings bridge with a thinking-on arm and prompt version 2.1 for reduced views, then freeze version 3 with 16 balanced answer orders and a minimum meaningful difference per test. The owner's open decisions are listed in the [roadmap](docs/roadmap-to-paper.md).
4. Go beyond short yes/no answers using the [proposed independent source](docs/next-study.md). Verify study conditions and permissions before using its rows. No publication or external processing has been approved for this extra source.
5. For the original texting hypothesis, keep agreement, willingness and irritation separate and rate replies blindly. The [draft](docs/study-design.md) is on hold. A future study or paid run needs its own decision. Keep this repository private.
