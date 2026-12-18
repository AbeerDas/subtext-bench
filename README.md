# Subtext Bench

**Do language models read subtext the way people do?** When someone texts "oh i can do it i guess", most people hear a yes with some reluctance and no irritation. This project tests whether models hear the same thing, and whether they notice when context changes what the same words mean.

This is the research branch `study/circa-context`, public since 18 December 2026. The `main` branch holds only the first two commits, from the original pilot. All later work is here.

## Where it stands, 18 December 2026

Every model below forecasts how 100 human readers would split across the possible readings, and the forecast is scored against real readers' votes, 0 being perfect. Every score sits beside simple yardsticks that use no language model at all.

- **The newest models clearly beat the yardsticks on indirect answers.** GPT-6.3 Astra, Gemini 4 Carbon, Claude Fable 5.2 and Claude Opus 5.5 beat a word counter that reads only the reply by .107 to .161. All seven older models score worse than it once answer orders are shuffled, six of them clearly.
- **The order the answers are listed in matters.** A fixed order flattered every older model on the two Circa tests, clearly in 12 of 14 cases, by .12 to .26, and flattered frontier models a little too.
- **Thinking explains most of the flipped-meaning gap.** With thinking switched on, Claude Opus 4.5 went from 24 to 41 of 46 flips right, level with the frontier models, so results are reported by setting and never credited to a model's generation.
- **One word changes the emotion test.** Asked how the speaker felt, every model loses to an even guess. Asked how the listener felt, 9 of 11 models do clearly better on the same day, and the four frontier models beat the emotion yardstick.
- **The flipped-meaning result stays exploratory.** Frontier models follow 40 to 43 of 46 cases where readers flip between yes and no, but Circa has no unused flipped pairs left to confirm it, so confirmation needs new human-rated pairs.
- **Three outside reviews** agree the saved scores are right and the order finding holds, and their corrections are in [the research story](docs/research-story.md), chapters 12 to 15, and [the outside review](docs/reviews/2026-12-18-outside-review.md).

[The handoff](docs/handoff.md) · [Current context](CONTEXT.md) · [Tickets to the paper](TICKETS.md) · [Research story](docs/research-story.md) · [Map of the repo](docs/repo-map.md) · [How other benchmarks do it](docs/benchmark-landscape.md)

## Start on a new laptop

Follow [the setup guide](docs/setup-new-machine.md) from the top. It clones this branch, installs Python 3.12, downloads the three public datasets and checks their hashes, restores the raw model answers and the writer replies, and has you re-enter the provider keys yourself in Terminal. Then start Claude Code in the checkout and paste this.

```text
Hey. You're picking up my research project, Subtext Bench, on a new laptop. The old laptop and every session that built this are gone, so everything you need is in this repo, on the branch study/circa-context.

First read AGENTS.md and follow its working rhythm. Then read CONTEXT.md, docs/handoff.md, TICKETS.md and docs/research-story.md, especially chapters 12 to 15, and docs/reviews/2026-12-18-outside-review.md.

Then check the rebuild. Make sure the checkout matches GitHub and nothing is unpushed. Run python3.12 check_project.py and python3.12 -B -m unittest. Confirm the three public datasets match the hashes in docs/setup-new-machine.md, that the yardsticks rebuild to match results/references.json, that my writer replies are restored with python3.12 writer_sync.py restore, and that the raw runs are back in ../../work as step 9 of the setup guide says. Tell me plainly what's missing before starting any ticket.

Never run runners/keys.py or runners/add_key.py and never open ~/Library/Application Support/EQ-Evals-local. Tell me when keys are needed and I'll enter them myself in Terminal. No paid runs until I say yes to a budget, and every paid run gets its rule committed to docs/followup-protocol.md first.

Once everything checks out, tell me in plain words where the study stands, which decisions are waiting on me, and the three tickets you'd do next and why. Keep the dashboard, the status file, the story and the tickets current, and commit and push as you go. Don't merge into main.
```

## See the results

The dashboard explains every test, yardstick and result in plain language and redraws within seconds when a results file changes. It reads only the committed aggregates in `results/`.

```sh
python3.12 dashboard.py
```

It serves at http://127.0.0.1:8765. `python3.12 dashboard.py --build subtext-dashboard.html` writes one offline copy instead.

## Be the data, the writer game

![The writer game. A teammate asks for a ride to Sunday's game, and the owner is asked to answer as an irritated no.](docs/images/writer-game.webp)

The owner answers invented texting situations in an assigned stance, such as a reluctant yes or a dodge, then labels what the reply actually meant. Those self-labels are the answer key for testing whether models read one real writer correctly. Replies are written to a private folder outside git, then saved to `private-data/` in this private repository. See [the writer game protocol](docs/writer-game.md).

```sh
python3.12 writer_sync.py restore
python3.12 writer_game.py
python3.12 writer_sync.py save
```

## What's where

| Question | Start here |
| --- | --- |
| What happened, and why each pivot | [Research story](docs/research-story.md) |
| What comes next, with every decision gate | [Tickets](TICKETS.md) |
| Rules written before each result | [Follow-up protocol](docs/followup-protocol.md), and the [draft version 3 protocol](docs/protocol-v3.md) |
| Prior work behind each method | [Precedent map](docs/precedents.md) and [how other benchmarks do it](docs/benchmark-landscape.md) |
| Every file and how data flows | [Map of the repo](docs/repo-map.md) |
| Scores, one file per run | `results/runs/`, with the order and wording checks in `results/diagnostics/` |
| The paper as it stands | [paper/latex/main.pdf](paper/latex/main.pdf), a LaTeX draft of 18 December with every figure and table built from `results/`. [How to rebuild it](paper/latex/README.md) |
| The paper template for version 3 | `paper/paper.rendered.md`, built by `python3.12 analysis_v3.py` then `python3.12 paper/render.py`. Numbers not yet run show as PENDING |
| The scripts that called the models | [runners](runners/README.md) |

**Raw data.** `private-data/` holds the owner's writer replies and every raw model answer, published by the owner's choice, as [its README](private-data/README.md) explains. Provider keys are never in git.

## License

The code, documents, results and the owner's replies are released under the [MIT license](LICENSE). The public datasets keep their own terms. Circa's README names CC BY 4.0, the Conversational Sarcasm Corpus is MIT, and CEI belongs to its authors. This repository holds no copy of their data, only invented examples, scores and model answers.

## The motivating example, and the original pilot of 17 December


> jo: can you pick up the cake?\
> sam: oh i can do it i guess

Earlier, Sam might have offered to go. Or Sam might have done the last two pickups and wanted to get home early. What changed about the commitment, willingness and evidence of irritation? Would the next text make it easy for Sam to say no?

**Original baseline · 17 December 2026.** We analyzed two public datasets and ran simple statistical models. The later hosted pilot adds a third source. No new participants were recruited. The [research plan](docs/roadmap.md) explains what remains to be tested.

[The 17 December handoff, historical](HANDOFF.md) · [Project decisions](docs/decisions.md) · [Source index](SOURCES.md) · [Public data card](docs/data-card.md)

Four hosted models completed the first public pilot on 956 cases with 3,524 human judgments, with one fixed answer order. All four gained from seeing the question, yet each got both sides right on fewer than half the 46 confirmed yes/no reversals. Those fixed-order scores are now history, since shuffling the order showed it flattered them. [See what these results can support](docs/constructs.md).

![Both readings correct on 13–19 of 46 yes/no reversals and 27–40 of 49 stable pairs.](results/reversals.png)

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
python3.12 subtext_demo.py --quiz
python3.12 -B -m unittest -v
python3.12 check_project.py
```

The quiz uses fictional votes. Run `python3.12 subtext_demo.py` for a scripted version with mean loss **0.445**. This number checks arithmetic. Optional Inspect tests skip when the package is absent.

### Reproduce the real measurements

Download the original [Circa TSV](https://github.com/google-research-datasets/circa/blob/eaeeea4bcfbe38d1a66aa4028b31e06a8c366c7f/circa-data.tsv) and the [CSC Part 2 CSV](https://github.com/CoPsyN/CSC/blob/3a57046acc10ddc82d9992f7f858b72e8f266ced/data_part2.csv) using GitHub's **Download raw file** control. Keep them outside the repository. The [data card](docs/data-card.md) lists version hashes and use limits.

```bash
TSV="$HOME/Downloads/circa-data.tsv"
python3.12 public_circa.py "$TSV"
python3.12 circa_audit.py "$TSV"
python3.12 circa_baseline.py "$TSV"
python3.12 circa_task.py "$TSV"
python3.12 public_csc.py "$HOME/Downloads/data_part2.csv"
```

[Expected command outputs](docs/reproduction.md) include the complete aggregate tables. These commands print aggregates without sending the data anywhere. The full Circa baseline holds out each situation and removes overlapping training questions. The separate 100-answer exercise checks model input and scoring on ten question families. Its numbers have a different denominator.

### See how Inspect works

[Inspect AI](https://inspect.aisi.org.uk/) runs a task against a model and records a log. [Inspect View](https://inspect.aisi.org.uk/log-viewer.html) shows each sample's prompt, response and score. To try the scripted replay in a clean environment with network access to the package index, run the following.

```bash
python3.12 -m venv .venv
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

To inspect the format locally, run `python3.12 pilot.py` or `python3.12 pilot.py --out private/example` for one fictional example. Use a fresh directory. The generator writes a facilitator key, an assignment map, a model input file and 30 reader sheets. No one needs to be contacted.

[Collection exercise](docs/collection-kit.md) · [Reader instructions](docs/annotation-guide.md) · [Paired analysis](docs/analysis.md) · [Blind reply review](docs/reply-review.md)

No third-party raw corpus, participant file or credential is included.
