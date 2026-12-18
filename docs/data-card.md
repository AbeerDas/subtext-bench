# Data card for the public pilot

> **Pilot update.** This page records earlier planning or source-specific checks. See the [completed results](results.md), [three-source protocol](pilot-protocol.md) and [run history](run-history.md) for current evidence.

**Scope.** This repository contains analysis code and aggregates. It provides links to two separately hosted files. Use the indicated versions to reproduce the analyses. The two corpora represent different tasks. There is no combined training set or composite score.

| Property | Circa | Conversational Sarcasm Corpus, Part 2 |
| --- | --- | --- |
| Original material | [Louis, Roth and Radlinski, EMNLP 2020](https://aclanthology.org/2020.emnlp-main.601/) · [source file](https://github.com/google-research-datasets/circa/blob/eaeeea4bcfbe38d1a66aa4028b31e06a8c366c7f/circa-data.tsv) | [Release and citation](https://github.com/CoPsyN/CSC) · [source file](https://github.com/CoPsyN/CSC/blob/3a57046acc10ddc82d9992f7f858b72e8f266ced/data_part2.csv) |
| SHA-256 of file analyzed | `98454df6b716dd7ff5f83a3db298849f05414688e81c2ee21b8e5a548ed897aa` | `612f37785daf7968cfa7cb62302af51d22c2856bcce249477bd579bdfb8904d7` |
| Download and environment | 17 Dec 2026, original tab-separated text, Python 3.12 | 17 Dec 2026, original non-demographic CSV, Python 3.12 |
| Material and unit | 34,268 elicited question–answer pairs across ten imagined situations. 171,320 interpretations. | 5,116 elicited replies in two imagined relationship conditions. 20,464 observer rows. A writer's score repeats four times. |
| Target | Eight choices for likely interpretation by the questioner. Retain uncertain and other votes. | Writer and observer sarcasm on a six-point scale. The situation annoyance question is a different construct. |
| Processing | Validate four or five votes and both majorities. Keep original rows for audit. Block matching questions across train and held-out context. | Group by writer and scenario, verify four observers and one consistent self-report, compare distributions and the stated cutoff. |
| Repetition | Questions, wording and some visible inputs repeat. [Grouping audit](replication-audit.md) | Writers and panels recur across items. No writer saw an identical situation in both roles. [Role analysis](public-csc.md) |
| Terms to recheck | [README license](https://github.com/google-research-datasets/circa#license) names BY 4.0 and links to BY-SA 4.0. Attribute the authors and clarify terms before rehosting or adapting rows. | The [repository license](https://github.com/CoPsyN/CSC/blob/main/LICENSE) is MIT. Preserve notices for licensed copies. Check permissions for any separate downstream use. |

## Appropriate use

- Study the published judgment task, text shortcuts, observer disagreement and performance on defined held-out cases. Cite the source authors and the file version.
- Keep relationships as supplied to each role. An unstated relationship can be unknown even if a writer imagined a friend.
- Treat the scripted cake conversation, worksheet tests and simulated answers as engineering fixtures. Keep these out of empirical results.

## Limits and handling

The prompts were elicited under study instructions. They do not establish how common these phrases are in private group chats or what people truly feel. Public online availability creates a possibility of model training exposure. Neither dataset licenses a general claim about people, cultures or an individual writer's intent beyond the provided judgments.

Keep original files in a separate local directory. No demographic supplements are required. Do not join identifiers to outside identities, score real individuals or use this work in consequential decisions. No private chat donation, scraping of inboxes, new annotation or provider requests were used. A future provider run would send text to that service. Review the specific processing and retention terms first.

For updates, recheck checksums, record the source changes and rerun the audit before comparing scores. If a source is withdrawn, stop distributing derivatives and reassess the provenance of affected results. See the [corpus guide](corpus-sources.md) for other candidate data and [reporting checks](standards.md) for release planning.
