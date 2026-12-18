# Continue Subtext Bench

[Current project status and continuation instructions](CONTEXT.md)

**Current checkpoint · private pilot using public data.** Read [scope](docs/scope.md), [machine-readable manifest](study.toml) and [protocol](docs/pilot-protocol.md) first. The original checkout matched the GitHub tree. All five original data commands reproduced. Python 3.12 and Inspect 0.3.298 passed all 52 original tests, including the four optional checks. The fictional 0.445 replay and a 100-row always-yes mock log (1.064) round-tripped. Hosted testing began after separate authorization. Credentials and logs must stay outside the checkout. Never launch a new chargeable run just because this file mentions one.

## Archived starting point

**Current decision, 17 December 2026.** Study ordinary text messages using public data. No recruitment. Keep the repository private. The central question is whether a model can read a reluctant yes while recognizing agreement and avoiding an unsupported inference of irritation. “Oh I can do it I guess” and “oh whatever yeah” motivated the project. University politics is one setting among many.

## First session in this checkout

Start at the root with [README.md](README.md) and [AGENTS.md](AGENTS.md). This folder is an existing Git repository with commits on `main`. There is no need to recreate the project or reconstruct a previous chat. Read [the original brief and decisions](docs/decisions.md) and [the roadmap](docs/roadmap.md) for the research context.

1. Check `git status -sb`, `git log -5 --oneline` and `git remote -v`. The intended private remote is [AbeerDas/subtext-bench](https://github.com/AbeerDas/subtext-bench). The first environment could not resolve GitHub from its shell, so the private repository was initialized through the GitHub connector. Prefer a fresh clone of its main branch on a development machine. The earlier local development checkout has separate commit history. Keep that history as a backup.
2. Run `python3 check_project.py` and `python3 -B -m unittest -v`. The handoff run found 48 passing tests and four optional Inspect skips. The [expected outputs](docs/reproduction.md) came from two original public releases. Both files were downloaded to the Mac's Downloads folder as `circa-data.tsv` and `data_part2.csv`. Keep them outside Git. Compare hashes with [the data card](docs/data-card.md).
3. Verify the private repository and branch with `gh repo view AbeerDas/subtext-bench --json nameWithOwner,visibility` and `git ls-remote origin refs/heads/main`. In a fresh clone the latter should match `git rev-parse HEAD`. If using the original local folder, fetch the remote and compare the two trees with `git diff --stat HEAD origin/main`. Prefer continuing in the fresh clone. Never force-push local development history over the remote.
4. With package-index access, create an isolated Python 3.12 environment, install [requirements.txt](requirements.txt), rerun the optional tests and try `python subtext_demo.py --inspect`. Verify that the mock log and export work. See [Inspect walkthrough](docs/inspect-field-guide.md). No model keys needed.
5. The next scientific step is a feasibility run using the [100-answer Circa task](docs/circa-inspect.md). Obtain model choices, permitted data processing and an explicit spend limit before starting any chargeable run. Ask for model IDs and a budget. Secrets stay in the local environment. Record results in a private copy of [the run record](docs/run-record.md).

## What to retain

- [Evidence of overlap](docs/related-work.md) rules out a broad novelty pitch. HedgeDecode tests response changes around the same hedge. Earlier work already models reader disagreement. The narrower three-axis claim needs new evidence. Rerun the literature search before submitting.
- [Circa](docs/public-circa.md) measures indirect answer polarity. The official release has 34,268 pairs, including 20 four-vote cases. Only 12 answers contain “I guess” and 24 contain “whatever.” Both majority columns reproduced exactly. A [simple answer-only model](docs/public-baselines.md) beat its question-plus-answer counterpart in all ten settings. Keep this shortcut control.
- [CSC Part 2](docs/public-csc.md) separates writer and observer sarcasm. The majority disagreed with writers more often in the best-friend condition than the colleague condition under our cutoff. The situations also varied. Use one task with relationship, familiarity, authority and burden tagged separately. Keep ties, unknowns and multiple roles. [Rationale](docs/relationships.md)
- No frontier systems have been evaluated yet. The 0.445 score in the quiz uses fictional votes. Do not present it as model performance. The [future three-axis study](docs/study-design.md) has tools and a draft protocol only.
- Prefer human-written material. AI may suggest contrasts and build tests. Preserve original evidence, protect the holdout, keep reader judgments separate from writer reports and assess the next reply independently. No inbox exports, participant records or live model logs belong in the repository.

## Suggested first message

> Continue from HANDOFF.md. Read docs/decisions.md, verify the private checkout, reproduce the public results and run the offline tests and Inspect mock. Keep the study public-data-only. Report what works, any discrepancies and the next experiment. No recruitment, paid calls or external model requests yet.
