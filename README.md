# Subtext Bench

[Current project status and continuation instructions](CONTEXT.md)

**When does context change how people read the same words?**

[Current scope](docs/scope.md) · [Public pilot protocol](docs/pilot-protocol.md) · [Machine-readable tasks](study.toml) · [Continue here](HANDOFF.md)

**[Results](docs/results.md) · [Run history](docs/run-history.md) · [Portable evaluation](docs/portability.md) · [Aggregate data](results/pilot.json)**

Four hosted models completed the public pilot on 956 cases with 3,524 human judgments. All four gained from seeing the question, yet each got both sides right on fewer than half the 46 confirmed yes/no reversals. On the emotion task, every model put too much probability on its top choice on average. Sarcasm and indirect answers have their own scores. [See what these results can support](docs/constructs.md).

![Both readings correct on 13–19 of 46 yes/no reversals and 27–40 of 49 stable pairs.](results/reversals.png)

Build the interactive report from the checked-in aggregates using only Python 3.11 or later. Open the resulting HTML file locally.

```sh
python3 report.py subtext-report.html
```

The [local dashboard](dashboard.py) shows every saved run, the open measurement problems and the roadmap in plain language. It reads [the pilot snapshot](results/pilot.json), one aggregate file per later run in `results/runs/` and [the project status](results/status.json). Served locally, it redraws within ten seconds of a new results file. `--build` writes a single offline copy instead.

```sh
python3 dashboard.py
python3 dashboard.py --build subtext-dashboard.html
```

## Be the data, the writer game

![The writer game. A teammate asks for a ride to Sunday's game, and the owner is asked to answer as an irritated no.](docs/images/writer-game.webp)

The owner answers invented texting situations in an assigned stance, such as a reluctant yes or a dodge, then labels what the reply actually meant. Those self-labels are the answer key for testing whether models read a real person correctly. Replies stay in a private folder outside git, then get saved to `private-data/` in this private repository. See [the writer game protocol](docs/writer-game.md).

```sh
python3.12 writer_game.py
python3.12 writer_sync.py save
```

## The motivating example


> jo: can you pick up the cake?\
> sam: oh i can do it i guess

Earlier, Sam might have offered to go. Or Sam might have done the last two pickups and wanted to get home early. What changed about the commitment, willingness and evidence of irritation? Would the next text make it easy for Sam to say no?

**Original baseline · 17 December 2026.** We analyzed two public datasets and ran simple statistical models. The later hosted pilot adds a third source. No new participants were recruited. The [research plan](docs/roadmap.md) explains what remains to be tested.

[Continue in a new local session](HANDOFF.md) · [Project decisions](docs/decisions.md) · [Source index](SOURCES.md) · [Public data card](docs/data-card.md)

## Three findings from the original public data

| Result from local analysis | Design decision |
| --- | --- |
| In [34,268 Circa answers](docs/public-circa.md), only 12 contained “I guess” and 24 contained “whatever.” Neither phrase stood alone. | Use the data to test indirect answers. They give little evidence on these particular phrases and have no willingness labels. |
| [A simple word-count model](docs/public-baselines.md) predicted reader votes better from the answer alone than from the question and answer in all ten held-out settings. Brier loss was 0.609 vs 0.631. Lower is better. | Include an answer-only control when testing whether a model benefits from context. This result is specific to that model and task. |
| Among [5,116 written replies](docs/public-csc.md), at least three of four observers disagreed with the writer about sarcasm on 19.4% of best-friend replies and 15.0% of colleague replies at a stated threshold. | Mix relationships within the task and report them separately. Contexts differed too. The comparison cannot isolate the effect of relationship. |

**Recommendation.** Build one test organized by the social action. Tag the relationship, familiarity, authority direction and stakes separately. Preserve overlapping roles and unknowns. Compare like with like before pooling. Keep writer intent, observer judgment and quality of a reply as separate outcomes. [How studies do it](docs/relationships.md) · [Twelve situations](docs/situations.md)

## Try it in five minutes

Use Python 3.11 or newer from the repository root. No package installs or keys are needed for these commands.

```bash
python3 subtext_demo.py --quiz
python3 -B -m unittest -v
python3 check_project.py
```

The quiz uses fictional votes. Run `python3 subtext_demo.py` for a scripted version with mean loss **0.445**. This number checks arithmetic. Optional Inspect tests skip when the package is absent.

### Reproduce the real measurements

Download the original [Circa TSV](https://github.com/google-research-datasets/circa/blob/eaeeea4bcfbe38d1a66aa4028b31e06a8c366c7f/circa-data.tsv) and the [CSC Part 2 CSV](https://github.com/CoPsyN/CSC/blob/3a57046acc10ddc82d9992f7f858b72e8f266ced/data_part2.csv) using GitHub's **Download raw file** control. Keep them outside the repository. The [data card](docs/data-card.md) lists version hashes and use limits.

```bash
TSV="$HOME/Downloads/circa-data.tsv"
python3 public_circa.py "$TSV"
python3 circa_audit.py "$TSV"
python3 circa_baseline.py "$TSV"
python3 circa_task.py "$TSV"
python3 public_csc.py "$HOME/Downloads/data_part2.csv"
```

[Expected command outputs](docs/reproduction.md) include the complete aggregate tables. These commands print aggregates without sending the data anywhere. The full Circa baseline holds out each situation and removes overlapping training questions. The separate 100-answer exercise checks model input and scoring on ten question families. Its numbers have a different denominator.

### See how Inspect works

[Inspect AI](https://inspect.aisi.org.uk/) runs a task against a model and records a log. [Inspect View](https://inspect.aisi.org.uk/log-viewer.html) shows each sample's prompt, response and score. To try the scripted replay in a clean environment with network access to the package index, run the following.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python subtext_demo.py --inspect
inspect view
```

The replay uses invented forecasts and requires no provider key. For a real comparison use [the public Circa task](docs/circa-inspect.md). Review data handling, choose exact model versions and set a spending limit first. Provider calls may incur charges. The local mock, export and log replay passed on Inspect 0.3.298. The hosted pilot used the separate version 2 prompt. Keep secrets and logs out of Git.

## Reading order

| Question | Notes |
| --- | --- |
| Is there a paper here? | [Decision and roadmap](docs/roadmap.md) · [Closest prior work](docs/related-work.md) · [Original planning brief, superseded](docs/Reading_Between_the_Lines.pdf) |
| Where do believable conversations come from? | [Data sources and permissions](docs/corpus-sources.md) · [Natural text, style and perspectives](docs/evidence-human-text.md) · [Optional transfer study](docs/public-transfer.md) |
| What have other teams tested? | [Pragmatics and replication](docs/evidence-pragmatics.md) · [Social and emotional benchmarks](docs/evidence-eq.md) · [Interactive environments](docs/evidence-interaction.md) |
| Can we trust the public labels and comparisons? | [Row-level label and leakage audit](docs/replication-audit.md) · [Arithmetic on the original paper](docs/public-evidence.md) · [Measurements](docs/public-baselines.md) |
| How do I run and review models? | [Public task](docs/circa-inspect.md) · [Inspect walkthrough](docs/inspect-field-guide.md) · [Run record](docs/run-record.md) · [Log export](docs/inspect-export.md) |
| How do we keep it reproducible? | [Standards and open checks](docs/standards.md) · [Project workflows](docs/workflows.md) · [Contributor instructions](AGENTS.md) · [Source index](SOURCES.md) |

## Later study, currently on hold

A [controlled pilot](docs/study-design.md) would use 12 situations, three histories and two wordings. Each reader sees one version of each situation. A future panel of 30 readers would supply five judgments per chat. The [measurement guide](docs/measurement.md) explains the score by hand. The [preregistration](docs/preregistration.md) remains a draft.

To inspect the format locally, run `python3 pilot.py` or `python3 pilot.py --out private/example` for one fictional example. Use a fresh directory. The generator writes a facilitator key, an assignment map, a model input file and 30 reader sheets. No one needs to be contacted.

[Collection exercise](docs/collection-kit.md) · [Reader instructions](docs/annotation-guide.md) · [Paired analysis](docs/analysis.md) · [Blind reply review](docs/reply-review.md)

All materials here are for private research planning. No third-party raw corpus, participant file, credential or evaluation log is included. Review code and data licenses separately before any public release.
