# What Circa can tell us about “I guess” and “whatever”

**The public data are useful for practicing disagreement measurement. They contain very few of the texts we want to study.** We ran the offline analyzer on all 34,268 question–answer pairs in [Circa](https://github.com/google-research-datasets/circa). Just 12 answers contained “I guess” and 24 contained “whatever.” Neither expression occurred as the entire answer. The two longer examples “oh i can do it i guess” and “oh whatever yeah” also had zero whole-answer matches after ignoring case and punctuation.

Circa asks how a questioner would interpret an indirect reply to a yes/no question. Its labels describe **answer polarity**. They cannot tell us whether the respondent was happy, reluctant or annoyed. The original questions and replies were elicited in ten imagined settings. These counts describe the release, with no model calls and no new participants.

## What readers agreed on

| Answer contains | Pairs | Votes | Unanimous pairs | No strict majority | Peer Brier |
| --- | ---: | ---: | ---: | ---: | ---: |
| All answers | 34,268 | 171,320 | 16,835 (49.1%) | 2,743 (8.0%) | 0.3559 |
| I guess | 12 | 60 | 2 (16.7%) | 2 (16.7%) | 0.6250 |
| Whatever | 24 | 120 | 8 (33.3%) | 2 (8.3%) | 0.5000 |
| Maybe | 45 | 225 | 19 (42.2%) | 8 (17.8%) | 0.4639 |
| None of these | 34,187 | 170,915 | 16,806 (49.2%) | 2,731 (8.0%) | 0.3555 |

- **I guess.** Five pairs had a strict majority for probably or sometimes yes, four for yes, one for no and two had no majority. After merging related labels, 11 had a yes majority and one a no majority. Collapsing the answers hides how much uncertainty readers heard.
- **Whatever.** Strict majorities were yes in ten cases, no in six, probably yes in two, middle in two, probably no in one and other in one. Two had no majority. After merging, 13 were yes, seven no, three middle and one other. An answer containing “whatever” can use the word in several ways. A keyword hit alone cannot identify a dismissive reply.

The cue search scans only the answer, matching whole words without regard to case. It allows whitespace between “I” and “guess.” Each row counts at most once per cue. Cue groups can overlap, though none did here. The separate whole-answer check compares sequences of word tokens after case folding. There are too few hits to claim that the cues cause disagreement. For that question use [matched conversations](study-design.md).

## Where the examples came from

Each count below is a pair. “Strict NA” means no label received three votes. Short topic names summarize the ten contexts in the [official description](https://github.com/google-research-datasets/circa#the-10-social-situations).

| Situation | Pairs | Strict NA | I guess | Whatever | Maybe |
| --- | ---: | ---: | ---: | ---: | ---: |
| Food preferences | 3,210 | 214 | 0 | 9 | 0 |
| Weekend plans | 3,465 | 257 | 2 | 1 | 1 |
| Reading | 3,445 | 293 | 2 | 4 | 2 |
| New neighbors | 3,356 | 252 | 2 | 0 | 4 |
| Coworkers | 3,452 | 243 | 2 | 0 | 18 |
| Music | 3,483 | 254 | 0 | 0 | 2 |
| Visiting | 3,487 | 239 | 1 | 8 | 4 |
| Old neighbors | 3,391 | 233 | 2 | 0 | 7 |
| Buying a home | 3,500 | 384 | 0 | 2 | 4 |
| Job change | 3,479 | 374 | 1 | 0 | 3 |
| **All** | **34,268** | **2,743** | **12** | **24** | **45** |

Food preferences and visiting account for 17 of the 24 “whatever” examples. The pool is uneven across topics, and several answers can share a question. Treat the comparisons as descriptive.

## Vote and label checks

The release contains 34,248 pairs with five votes and 20 with four. We used every observed vote, giving 171,320 of 171,340 possible votes (99.99%). No vote was imputed. Unanimity means all available voters agreed. Three votes are required for a strict or relaxed majority on either row size. A 2–2 tie has no majority. An “Unsure” vote is an individual judgment and can itself win a majority.

| Check | Strict | Relaxed |
| --- | ---: | ---: |
| Pairs with no majority, recomputed | 2,743 | 771 |
| Pairs with no majority, supplied | 2,743 | 771 |
| Rows where computed and supplied labels differ, including NA | 0 of 34,268 | 0 of 34,268 |

The strict count uses all eight categories. The relaxed calculation merges probably or sometimes yes with yes, probably no with no and unsure with middle **before** tallying votes. Conditional yes and other stay separate. This resolves 1,972 pairs that lacked a strict majority. The totals reproduce [Louis, Roth and Radlinski, EMNLP 2020, Tables 7–8 and §3.7](https://aclanthology.org/2020.emnlp-main.601.pdf#page=5).

**Peer Brier** measures how much one vote differs from the others. Hold out each vote in turn. Use the label frequencies among the remaining three or four readers as a forecast. Subtract one from the probability for the held-out label, square all eight resulting values and sum them. Average across held-out votes, giving each vote equal weight. Lower means closer agreement. Unanimity scores 0. Four yes votes and one no yield 0.5. This diagnostic sees other votes on the very same item, so it has an information advantage over a text-only model. Its score is also on a different label set from Subtext’s three willingness choices.

## Reproduce the results

Download the raw `circa-data.tsv` from the [official release revision](https://github.com/google-research-datasets/circa/tree/eaeeea4bcfbe38d1a66aa4028b31e06a8c366c7f) outside this repository. The file analyzed here has SHA-256 `98454df6b716dd7ff5f83a3db298849f05414688e81c2ee21b8e5a548ed897aa`.

Run from the repository root with Python’s standard library. The tests use synthetic fixtures. The analyzer runs offline, prints aggregate results only and creates no dataset copies.

```bash
python3 -m unittest -v test_public_circa
python3 public_circa.py "$HOME/Downloads/circa-data.tsv"
```

The [published field order](https://github.com/google-research-datasets/circa#corpus-format) is `id`, `context`, `question-X`, `canquestion-X`, `answer-Y`, `judgements`, `goldstandard1`, `goldstandard2`. Use the original UTF-8 tab-separated file. The code splits `judgements` on `#`, tallies individual votes and checks the results against the two aggregate fields. The official description mentions five votes per row. The coverage check above documents the four-vote exceptions in this release.

Credit the original authors when using the data. The repository’s license text names Attribution 4.0 while its link points to Attribution-ShareAlike 4.0. Check applicable terms before redistributing any source material. No dataset is bundled here.
