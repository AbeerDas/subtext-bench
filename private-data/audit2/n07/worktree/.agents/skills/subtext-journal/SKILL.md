---
name: subtext-journal
description: Close a Subtext Bench checkpoint. Record the research story, update tickets and the precedent map, refresh status and context, then commit and push. Use after any finished run, result, pivot, decision gate or doc change.
---

# Journal a checkpoint

Work from the repository root. Do every step, in order, before moving to new work.

1. **Story.** Add or extend a dated chapter in [the research story](../../../docs/research-story.md). Use the four parts, what we thought, what we did, what we found and what changed. Give numbers with what they mean, the commit, and the guardrail that makes the result trustworthy, such as a rule fixed before scoring, a yardstick, held-back votes or a skeptic's check. Add a row to the running ledger with time in PST, step, cost and commit.
2. **Tickets.** In [the tickets](../../../TICKETS.md), close finished tickets with their outcome and commit, add tickets the result created, and record which path any decision gate took. Re-plan the next tickets when a pivot changes them.
3. **Precedent.** For any new method choice, search for prior work that supports or contradicts it and add a row to [the precedent map](../../../docs/precedents.md) with the source link and what it shows. Say plainly when nothing close exists.
4. **Status.** Update `results/status.json` (stage, findings, roadmap, checks, lineup) and the top of CONTEXT.md so the dashboard and the next session see the same picture.
5. **Verify.** Run `python3.12 check_project.py --write`, `python3.12 check_project.py` and `python3.12 -B -m unittest`. Read `git status --short --untracked-files=all` and confirm nothing private is staged.
6. **Commit and push.** Stage the specific files, commit with one short plain line, read `git show --stat`, and push to `study/circa-context`.

Never let a checkpoint end with work only on disk. If tests fail, fix them or say so in the story before committing.
