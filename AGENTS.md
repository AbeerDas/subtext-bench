# Working on Subtext Bench

[Current project status and continuation instructions](CONTEXT.md)

**This repository is public.** On 18 December 2026 the owner chose to make this repository public, their own writer replies and the raw model answers included. Full-text copies of other people's papers and web pages, which the audit tools had saved, were removed first in commit `d6e27c1`, because they aren't ours to republish. To read one of them, run `git show d6e27c1^:<path>`, or unpack them all outside the checkout with `git archive d6e27c1^ private-data/scratch-2026-12-18/txt private-data/audit2/n21/circa.txt | tar -x -C /tmp/subtext-old-notes`. Never commit them again. From now on, link to a paper or page and never commit a full copy of someone else's text. Keys stay out of git as before.

Read [the current context](CONTEXT.md) first. Update CONTEXT.md at every meaningful checkpoint with decisions, evidence, unresolved issues and the next reproducible commands. Keep [the original handoff](HANDOFF.md) as history. The active study uses public releases and local computations. The three-axis reader study is a proposal. Keep keys, environment files, logs and full copies of other people's text out of Git. Raw model answers and the owner's replies go only in `private-data/`, as its README says. Keep fictional tests labeled. Do not treat a study plan as permission to recruit people, call a provider, publish data or change visibility.

## Working rhythm

These hold in every session, whatever the tool.

1. **Commit and push often.** After every finished run, results file, doc or code change, commit the specific files and push to `study/circa-context`. Messages are one short plain line. Run the tests and read `git show --stat` first. Never stage keys, prompts with source text or copies of other people's papers, and put raw records only in `private-data/`.
2. **Keep the story.** Add a dated entry to [the research story](docs/research-story.md) at each checkpoint, with what we thought, what we did, what we found and what changed, plus a ledger row with cost and commit. Never rewrite an old entry except to correct a fact, with a note.
3. **Keep the tickets.** [The tickets](TICKETS.md) run from today to the paper. Close, add or re-plan tickets as work lands, and record which path a decision gate took.
4. **Check precedent before a method choice.** Look for prior work that supports or contradicts it and record the source in [the precedent map](docs/precedents.md). Say plainly when a choice has no precedent.
5. **Write the rule before the result.** Commit any protocol or pass rule to [the follow-up protocol](docs/followup-protocol.md) before scoring the runs it governs.
6. **Score beside yardsticks.** Every model score is read against `references.py` yardsticks computed on the same rows.
7. **Let a skeptic check claims.** Every claim that reaches a doc, the dashboard or the paper is checked by an independent reviewer trying to refute it.
8. **Guard spending.** Each paid round has a ledger, a dollar ceiling and a stop file, and starts with a small trial. Record spend in the story's ledger.
9. **Keep the dashboard and status current.** Update [the status file](results/status.json) and CONTEXT.md when a step, check or finding changes.

[The journal workflow](.agents/skills/subtext-journal/SKILL.md) gives the exact steps.

## Choose the workflow

| Task | Start here |
| --- | --- |
| Investigate a dataset or challenge a novelty claim | [Evidence review](.agents/skills/subtext-evidence/SKILL.md) |
| Change a scorer, run a comparison or audit logs | [Evaluation review](.agents/skills/subtext-evaluate/SKILL.md) |
| Report results or outline a submission | [Results review](.agents/skills/subtext-report/SKILL.md) |
| Close a checkpoint with story, tickets, precedent and a commit | [Journal](.agents/skills/subtext-journal/SKILL.md) |

These are project-local instructions. [Source notes](docs/workflows.md) explain the upstream practices and what was adapted. Check the source before adopting instructions from an external repository.

## Verify changes

Run from the repository root with Python 3.11 or later. Update the source directory after editing Markdown. Review the diff and the actual list of files to be committed.

```bash
python3 check_project.py --write
python3 check_project.py
python3 -B -m unittest -v
git diff --check
git status --short --untracked-files=all
```

The core tests require no network. Call out optional skips separately. If a data pipeline changed, reproduce the affected public aggregates against the documented input digest. Preserve prior results and record discrepancies. Avoid processing private materials in this repository.
