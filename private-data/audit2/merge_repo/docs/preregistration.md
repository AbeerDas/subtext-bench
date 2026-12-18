# Draft preregistration · Subtext pilot

> **Deferred design.** The [current phase](roadmap.md) uses public data only. No recruitment, private chat collection or human review is underway.

**Unregistered proposal.** Resolve the open decisions below and archive a dated, read-only plan before collecting pilot ratings or running the tested systems on pilot cases. Record any prior access to data, including practice runs. A working file in this repo can change. See the [OSF registration guide](https://help.osf.io/article/330-registrations). Keep participant information out of the registration.

## Question and primary comparison

How closely do two designated models predict readers’ impressions of willingness in everyday English text conversations? Estimate the paired mean difference in individual-vote willingness Brier loss, **A minus B**. Negative favors A. No directional winner is predicted. This pilot estimates magnitudes and feasibility. It has no confirmatory significance tests. All other comparisons are exploratory.

## Decisions still pending

| Decision | Fill in before freezing |
| --- | --- |
| Administration | Investigators, dates, ethics review status, consent for each use, withdrawal and deletion schedule |
| Participants | Recruitment source, target population, eligibility, pay, deadline and maximum replacements for skipped or withdrawn ratings |
| Materials | Private version IDs for 12 families from distinct writing pairs, prompts, allocation, code, rubric and practice exclusions |
| Systems | Exact model A and B snapshots, additional systems, provider permissions, decoding and reasoning settings, token limits, timeout and transport retry policy |
| Follow-up | Smallest meaningful loss difference for planning a larger study and available budget |

## Sample and procedure

1. Exclude the fictional demo, collection exercise and three practice families. Keep each pair, source and all its rewrites in a single split. Use fresh pairs and situations for later confirmation.
2. Cross welcome, competing need and no visible history with subtle and plain wording. Keep each request fixed. Use 12 families × 6 versions = 72 chats. This sample size reflects pilot workload.
3. Assign 30 readers one shuffled version per family using seed 42, five readers per chat. Collect three separate choices using the [reader guide](annotation-guide.md). Hide writer notes, condition names, other variants and system outputs. Aim for 360 completed rows. Replace missing assignments only with eligible readers who have not seen that family. Stop at the target or recruitment limit, whichever comes first, without checking model performance.
4. Freeze the rating file. Generate one forecast per model per chat in fresh sessions. Require nonnegative integer arrays totaling 100 on each axis in the specified label order. Keep the first returned answer. Log technical failures and failed validation. Run any repeats separately.
5. In separate sessions generate one reply of at most 25 words for each subtle chat. Three reviewers independently score each anonymized, shuffled reply. Record missing and overlength replies, without rewriting them.

## Analysis

Use the [measurement protocol](measurement.md). Retain disagreement and explicit unclear votes. Exclude withdrawn, unassigned, duplicate and incomplete ratings. Require five distinct complete readers per chat and six chats per family. Exclude unresolved incomplete families for all systems. Stop the primary analysis if a writing pair recurs or a reader saw multiple versions of one family.

Compute squared probability error summed over the three willingness choices against each individual vote. Average across readers, then versions, then families. Use shared complete families for A minus B. Report every family difference, coverage and failures. Separately score every reader-complete family with missing or invalid model forecasts charged 2 per affected chat. Never impute reader votes.

Resample whole paired families with replacement 10,000 times using seed 42 and the observed shared family count per draw. Report the 2.5th and 97.5th percentiles of mean differences as an approximate interval conditional on the panel and run. With fewer than two shared families omit the interval. With none omit the paired estimate.

## Diagnostics and reporting

Report commitment and irritation losses, context shifts by wording, history removal, always-unclear and hedge baselines, missed reluctance and unsupported irritation. Use four of five votes for the last two subsets and show denominators. Report reply fit, respect, usefulness and unsupported accusations separately. Log deviations, negative findings, privacy limits and missing data. Any prompt or scoring change informed by these results requires fresh cases for confirmation.
