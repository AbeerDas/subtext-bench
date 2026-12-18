# Resume Subtext Bench here

**Emotion audit and stronger-model follow-up · 17 December 2026 · private branch `study/circa-context`.** Update this file at each meaningful checkpoint. Start here regardless of coding tool. The [earlier handoff](HANDOFF.md) is historical. The original pilot is complete. The user authorized stronger models on the same public material. See the [follow-up protocol](docs/followup-protocol.md) before interpreting changes. Keep credentials, prompts with source text, participant identifiers, per-item votes and raw results outside Git.

## What question are we answering?

Does the model change its reading when people change theirs, and stay steady when the words are sufficient? “I guess” and “whatever” were starting examples. The [scope](docs/scope.md) includes refusal, pressure, credit, teasing, understatement, sarcasm and relationship cues. Current evidence covers three particular judgments. No general EQ score. New claims about willingness, irritation and the quality of the next text still need independent ratings.

## Follow-up in progress

The initial score audit reproduced the loss from the saved responses. Retest protocol `13c5f4f`. Both stronger-model smoke requests passed. The original interface example mentions listener and the instructions say speaker. Keep the [variant plan](docs/followup-protocol.md) distinct from the original scores. The follow-up separates answer formatting, panel instructions, confidence and scenario-specific information. Preserve the original [pilot data](results/pilot.json). New attempts and completions live in the separate local directory `../../work/round2`. Check the files before resuming and never duplicate a completed request. Save aggregate checkpoints and refresh this file while working. The next deliverable is a plain-language dashboard with versioned results.

## Original pilot

- [Results](docs/results.md) and [aggregate snapshot](results/pilot.json) cover four hosted systems, 956 scored texts and 3,524 judgments. Practice examples are separate. All systems benefited from seeing the question. Two also benefited from the extra setting. In 46 confirmed yes/no reversals, top choices got both questions right only 13–19 times. All four overestimated support for their most probable emotion on CEI. No declaration of a winner.
- [Run history](docs/run-history.md) accounts for 7,776 successful hosted responses and nine failed transport attempts, roughly $0.81 at measured token counts and listed rates. Provider calls are finished. Two separate local MLX letter diagnostics are unsuitable for the generated-forecast table. No new human judgments were solicited.
- [Manifest](study.toml), [protocol](docs/pilot-protocol.md) and [independent checks](docs/comparison.md) define what to reproduce. Baseline `a9fc7ae`, primary protocol `c6c4e50`, enriched challenge `7694e3a`, model scores `629309f`. The primary sample never selected on votes. The exploratory challenge selected on two votes per row and used only the other three for scores. Never pool the samples.
- All five original public-data commands matched archived output. Python 3.12.14 with Inspect 0.3.298 verified the fictional 0.445 example, a 100-row always-yes mock log scoring 1.064 and log export. Hosted version 2 used direct API requests. A second evaluation framework can import the same outputs without recontacting providers.
- [Psychological design](docs/constructs.md), [writing guide](docs/writing.md), [figure guidance](docs/figures.md), [decision history](docs/decisions.md) and [generated source index](SOURCES.md) hold the research context. AI agents implemented and reviewed the pilot. A human scientific review is still needed before submission.

**Verification checkpoint.** The clean package regenerated the offline report byte for byte. 68 tests passed with Inspect. Without it, 64 passed and four optional checks skipped. The six sections and the fictional chat controls were tested in a browser. The original branch on GitHub remains private. [Figure source](figure.py) recreates the [confirmed-pair plot](results/reversals.png) using Matplotlib. The figure counts every confirmed pair, including the invalid Gemma forecast as a miss.

## Anywhere, offline

Check out this branch from the private repository. From its root, use Python 3.11 or newer. This rebuild uses the reviewed aggregates, with no private source data, dependencies or credentials.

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

1. Recheck the direct forecasts under counterbalanced label order on fresh groups. Ten pilot repeats indicate order effects. Freeze the design and a minimum meaningful difference first.
2. Go beyond short yes/no answers using the [proposed independent source](docs/next-study.md). Verify study conditions and permissions before using its rows. No publication or external processing has been approved for this extra source.
3. For the original texting hypothesis, keep agreement, willingness and irritation separate and rate replies blindly. The [draft](docs/study-design.md) is on hold. A future study or paid run needs its own decision. Keep this repository private.
