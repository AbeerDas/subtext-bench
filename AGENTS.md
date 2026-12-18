# Working on Subtext Bench

[Current project status and continuation instructions](CONTEXT.md)

Read [the current context](CONTEXT.md) first. Update CONTEXT.md at every meaningful checkpoint with decisions, evidence, unresolved issues and the next reproducible commands. Keep [the original handoff](HANDOFF.md) as history. The active study uses public releases and local computations. The three-axis reader study is a proposal. Keep raw data, transcripts, private identifiers, ratings, logs, environment files and secrets out of Git. Keep fictional tests labeled. Do not treat a study plan as permission to recruit people, call a provider, publish data or change visibility.

## Choose the workflow

| Task | Start here |
| --- | --- |
| Investigate a dataset or challenge a novelty claim | [Evidence review](.agents/skills/subtext-evidence/SKILL.md) |
| Change a scorer, run a comparison or audit logs | [Evaluation review](.agents/skills/subtext-evaluate/SKILL.md) |
| Report results or outline a submission | [Results review](.agents/skills/subtext-report/SKILL.md) |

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
