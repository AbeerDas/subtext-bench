# How to mix relationships and split the cases

Research and design notes · 17 December 2026

**Run the same models across the full mix. Keep separate results for each relationship the source actually identifies.** A single score can hide a model that reads hesitation well between friends but calls every terse coworker irritated. Six separate benchmarks would make that comparison harder and leave very little evidence in each one.

For the first pass, use published reader judgments without recruiting anyone. Keep the source’s natural mix. For a separate experiment about what changes when the relationship changes, hold the words fixed and vary one piece of background. Only the second design can isolate a model’s response to the added relationship cue.

## What can be tested with public data today?

### Start with CSC for a relationship contrast

The [CSC Part 2 analysis](public-csc.md) compares best-friend and colleague scenarios without recruiting anyone. The writer and at least three of four outside observers landed on opposite sides of the sarcasm scale for 19.4% of best-friend replies and 15.0% of colleague replies. All 128 writers experienced both conditions, but no writer saw the same exact situation text in both roles. This measures disagreement on sarcasm under two imagined relationships. It cannot establish how often real friends misunderstand each other.

### Use Circa for indirect answers

[Circa’s paper](https://aclanthology.org/2020.emnlp-main.601.pdf) has a useful complication. The people writing the answers and the people interpreting them saw **different descriptions**. Table 12 gives the answer writer’s instructions. Table 13 gives the reader’s context. The [released format](https://github.com/google-research-datasets/circa#corpus-format) includes the latter, the question, the answer and reader votes. The [local file check](public-circa.md) found **34,248 pairs with five votes and 20 with four**. The numbers in the first column below are the appendix situation numbers, **not row IDs**.

| Situation | Roles given to the answer writer | Relationship visible in the reader’s context field |
| --- | --- | --- |
| 1, 2, 3, 6 · food, weekends, books, music | Friends | Unstated |
| 4 · moving in | New neighbors | New neighbors |
| 5 · leaving work on Friday | Friends who also work together | Colleagues |
| 7 · arriving from out of town | Friends | Unstated |
| 8 · running into each other again | Childhood neighbors who lost touch | Childhood neighbors |
| 9, 10 · buying a home or changing jobs | Friends | Unstated |

Seven of ten **situation descriptions** omit the tie. This is a count of scenarios, not a percentage of dialogue rows. A particular question or answer could still name the relationship. The table describes the context field alone. Never silently add “friend” to the reader prompt or use the differently ordered scenario numbers in the main paper’s examples.

1. Run [the Circa summary](../public_circa.py) on a local copy as a first check. For the relationship analysis, map the exact context strings to the rows above and flag unseen strings. Keep the author’s role and the visible role in separate fields.
2. Keep all ten situations, including those without a named relationship. For each, show the number of distinct questions, answers, unanimous responses, and cases without a three-vote majority. Preserve all four or five available interpretation votes per pair and divide by the actual vote count. Inspect how often the target phrases occur before promising a comparison about “I guess.”
3. Give each model the reader’s context, question and answer. Compare its predicted distribution over **Circa’s original interpretations** with the votes. For a context-removal check, repeat with only the question and answer. This removes topic details too. A difference measures sensitivity to the whole context.
4. Report each situation separately before combining any. Comparing a new neighbor with a childhood neighbor mixes prior contact, place, topic and the wording of the questions. Describe the difference as a pattern in these scenarios. A firm answer about food preferences is poor evidence of a willingness to do a favor.

Circa’s vote labels do not measure irritation or willingness. Its [archived README](https://github.com/google-research-datasets/circa#license) names one Creative Commons license and links to another. Keep the data local and publish references, code and aggregate findings while the terms remain unresolved.

### Use other sources for separate checks

| Resource | What you can do without new raters | Limit |
| --- | --- | --- |
| [CEI preprint, §3](https://arxiv.org/html/2603.09993v1) and [data card](https://huggingface.co/datasets/jonc/cei-benchmark/blob/main/README.md) | Compare inferred emotion labels by the speaker’s direction of authority. The paper reports 217 peer, 61 higher-to-lower and 22 lower-to-higher situations. Cross-tabulate the five communication types first. The card specifies CC BY 4.0 for data. | The smallest group is thin even before splitting. Emotion labels do not give a reluctance key. Preserve the published split for replication and check [the version issue](evidence-eq.md) before citing baselines. |
| [SCRIPTS, ACL 2026](https://aclanthology.org/2026.acl-long.1074.pdf) and [release](https://github.com/rladmstn1714/SCRIPTS) | Test whether a model invents implausible relationships in dialogue. There are 580 English and 567 Korean movie conversations with graded plausibility labels. | Fictional speech differs from texts. The repository lists CC BY-NC-ND. Use the published method as a reference and keep script excerpts and rewrites out of this repo. |
| [MaiChat paper, §3.3](https://aclanthology.org/2026.lrec-1.123.pdf) and [release documentation](https://datashare.ed.ac.uk/bitstreams/1fa2c7f0-d3e1-45da-a264-446b49206e8f/download) | Check how people who know each other type. Look at short replies, punctuation and repeated hedges by conversation. | The paper gives a relationship mix for 42 chats. The release describes 50 and does not document a per-chat tie field. Leave individual ties unknown. |

Keep these tasks on separate score sheets. Combining all of them into “friends versus bosses” would mix the data source, task, language and rating scale with the relationship.

## What published benchmarks actually split

| Design | Precedent | Lesson for Subtext |
| --- | --- | --- |
| A small balanced grid | [EmoBench, ACL 2024, §3](https://aclanthology.org/2024.acl-long.326.pdf) crosses personal versus social relationships with whose problem it is and whether to choose words or an action. Each of eight combinations has 25 items. | Balance a few questions the study can answer. Grouping a supervisor with a coworker would hide a power difference here. |
| Relationship and access to information | [SOTOPIA, ICLR 2024, pp. 3–4](https://maartensap.com/pdfs/zhou2024sotopia.pdf) uses family, friend, romantic partner, acquaintance and stranger. The tie constrains which people can enter a scenario and how much they see about each other. | A familiar person can know more. To test the effect of a role label alone, give everyone identical prior messages. Add personal history in a separate comparison. |
| Roles, setting and norms | [SocialDial, SIGIR 2023, §§3–4](https://arxiv.org/pdf/2304.12026) distinguishes five broad social groupings from eight role pairings, including peer–peer, chief–subordinate and customer–server. It records context and social norms separately. | “At work” describes a setting. The person texting could be a friend, supervisor, client or several of these at once. |
| Multiple plausible ties | [SCRIPTS, §3.2 and Table 1](https://aclanthology.org/2026.acl-long.1074.pdf#page=3) reports that readers found 19% of movie-level relationships irrelevant in a given exchange. Several descriptions could fit one scene. | Preserve overlapping ties. Keep a distinction between a documented real-world tie and what a stranger reading the exchange can see. |
| Different forms of power | [Prabhakaran et al., LREC 2012, §3](https://aclanthology.org/L12-1597.pdf) separates hierarchical power, situational power, influence and control of communication in email threads. | Having the only spare key gives someone practical leverage. It does not make them the other person’s supervisor. |
| Power crossed with familiarity or burden | [A study of refusals, Table 1](https://www.degruyterbrill.com/document/doi/10.1515/pr-2025-0046/pdf#page=11) crossed equal versus unequal power with low versus high social distance. [Workplace requests](https://www.sciencedirect.com/science/article/abs/pii/S0378216625001213) crossed three ranks with two levels of imposition. | Close relationships can involve authority. Staying late is a bigger request than forwarding a file. Check both before attributing a change to power. Neither study sets a universal rule for English texting. |
| Keeping repeated speakers together | [DDRel, AAAI 2021, §4.3](https://arxiv.org/pdf/2012.02553#page=4) groups 13 relationship types into coarser categories and keeps all sessions from the same pair in one train, development or test split. Its 21 neighbor sessions come from only two pairs. | Count independent pairs alongside messages. Repeated conversations improve context without creating more independent people. |

## A small coding scheme

These are proposed fields for analysis. They describe **the exchange being tested**. Preserve the original source labels alongside them. Always orient the exchange from the requester Jo to the person replying, Sam.

| Field | Suggested values | How to decide |
| --- | --- | --- |
| Active ties | friend, partner, relative, housemate, coworker, neighbor, acquaintance, service contact, stranger, other, unknown | Keep every tie supported by the available evidence. “Friend and coworker” is valid. Use stranger only when the source establishes that they have never met. |
| Prior contact | first contact, occasional, regular, formerly familiar, unknown | Record contact history separately from emotional closeness. Daily coworkers may barely know each other outside work. |
| Closeness | close, explicitly distant, unknown | Use direct descriptions or self-reports. A sibling, spouse or old neighbor gets no automatic closeness score. |
| Formal authority | requester higher, peer, replier higher, unknown | Who can assign or evaluate the other person’s work here? Use peer when equal standing is established. A job title alone may not settle reporting lines. |
| Practical dependency | requester depends on replier, replier depends on requester, mutual, no special dependency stated, unknown | Record a specific constraint beyond the favor itself, such as sole access to the building. |
| Situation | favor, invitation, coordination, feedback, other | Also record private versus group audience, task burden and whether the request has been repeated, when observable. |
| Evidence for each label | source metadata, writer instructions, visible context, visible message, experimental assignment, unknown | Keep hidden annotations out of the model prompt. Mark conflicts explicitly. Do not infer closeness from punctuation or infer rank from a hesitant answer. |

For example, two close friends can work the same shift while one approves the other’s hours. Record friend and coworker, close, requester higher if Jo approves Sam’s hours. If the prompt says only that they work together, the reader-visible tie is coworker and authority remains unknown. Keep both records. Missing metadata is different from a reader choosing “unclear” about willingness.

## How to build a controlled follow-up without recruiting

Write a small set of **original fictional probes** and label them as such. A first pass could use 12 different favors and three versions per favor, for 36 model inputs. Keep this separate from the [72-chat reader pilot](study-design.md). Never transfer votes from a public exchange to an edited version.

| Six distinct work favors | Six distinct everyday favors |
| --- | --- |
| Vary who has formal authority. Jo and Sam work together regularly. Jo manages Sam, they are equal peers, or Sam manages Jo. | Vary contact history. Jo and Sam are neighbors meeting for the first time, neighbors who occasionally chat, or neighbors who have spoken daily for years. |
| Example · “could you bring the spare charger tomorrow?” / “oh yeah i can i guess” | Example · “can you grab my package from the lobby?” / “yeah sure i guess” |

Keep the request, reply, wording of all earlier texts, audience, timing and burden identical within each set of three. Change only the factual setup. Use plausible requests in all versions. Add some straightforward offers and refusals across the 12 favors so the model cannot presume every case hides resentment. Run each version in a fresh conversation and shuffle presentation order.

For each favor, plot how much the model’s predicted shares for acceptance, reluctance and irritation move from the middle condition to either alternative. A jump from 20% to 65% is **45 percentage points of model sensitivity**. Without matched reader votes, there is no measured accuracy or established direction for that jump. Compare authority within the work set and contact within the neighbor set. Comparing the two sets head-to-head would mix role, setting and task.

For broader coverage later, sample friends, partners, relatives, housemates, coworkers and neighbors. Start with equal numbers of distinct favors per group for coverage, rotate the same types of favors across groups and include both directions of authority where realistic. Designate one primary group per case before looking at outputs if reporting an equally weighted average. Keep additional ties for descriptive tables. Equal weights describe the designed test. Estimating everyday frequency requires evidence about the population’s actual mix.

## What stays together when splitting

- **Same underlying favor, different histories or roles.** These are matched versions of one case family. Keep them together in development or evaluation. Compare a model’s changes within each family, then average across families. Twelve favors are still twelve families after creating 36 prompts.
- **Same people, different favors.** Keep the pair together across splits and account for repeated pairs in uncertainty estimates. If testing transfer to entirely new people, keep every conversation linked by a shared person together. Report when the source has no stable identifiers.
- **Circa’s repeated questions.** The paper reports 3,431 unique questions and up to ten answers per question. Keep versions of a question together, check repeated wording across situations, and count answers separately from questions. The release lacks stable participant IDs. A split by question cannot establish generalization to unseen people.
- **A held-out setting.** [Circa §4](https://aclanthology.org/2020.emnlp-main.601.pdf#page=6) compares random splits with ten runs holding out one situation at a time. For a frozen model, reserve intact situations during prompt development. Holding back the Friday work scenario tests transfer to that scenario. A claim about all coworkers would require several different coworker situations.

Before reporting results, show counts by source, situation, known and unknown ties, authority direction, independent families and identifiable pairs. Keep unknowns in the overall analysis. Flag missing or sparse combinations and report no estimate for an empty cell. The primary evidence should remain the model’s performance on the original, human-labeled task. The fictional comparisons explain how the model reacts when one relationship cue changes.
