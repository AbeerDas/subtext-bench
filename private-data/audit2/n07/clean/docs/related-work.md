# What can we learn from a reluctant yes?

“oh i can do it i guess” can sound like a commitment made without much enthusiasm. Does it also sound irritated? The [pilot](study-design.md) asks readers each question separately. The proposed primary loss measures willingness forecasts. The context check asks **how much those judgments change** when the same request and answer follow different messages. The current [public-data study](roadmap.md) establishes which parts can already be measured.

## What earlier work covers

| Question | Precedent and implication for this study |
| --- | --- |
| Does “I guess” signal reluctance? | [Caprario’s classroom study](https://doi.org/10.1163/26660393-bja10066) documents several uses, including uncertainty and reluctant agreement. Spoken classroom examples motivate the contrast. How readers interpret a short text remains an empirical question. |
| Can we measure indirect agreement? | [Circa](https://aclanthology.org/2020.emnlp-main.601/) collected 34,268 question and answer pairs. Its [data](https://github.com/google-research-datasets/circa) contain 171,320 judgments, including conditional answers. [Twenty rows have only four votes](public-circa.md). Our extra question is whether willingness shifts even when readers still hear a yes. |
| Can we hold the wording fixed? | [DRInQ](https://aclanthology.org/2026.acl-long.1597/) varies context around identical questions to test implied meaning. [Jang et al. (2024)](https://aclanthology.org/2024.figlang-1.1/) compare sarcasm judgments with long, short and absent context. We vary the earlier reason for accepting a request and separately vary the hedge in the answer. |
| Whose interpretation counts? | [Jang and Frassinelli (2025)](https://aclanthology.org/2025.iwcs-main.23/) document mismatches between speakers and observers about sarcasm. [DisCo](https://aclanthology.org/2023.findings-acl.287/) models distributions of judgments. We forecast votes among the readers sampled and keep the writer’s account separate. |
| Can previous exchanges help? | [Khattri et al. (2015)](https://aclanthology.org/W15-2905/) used authors’ earlier tweets to predict sarcasm. [Plepi and Flek (2021)](https://aclanthology.org/2021.findings-emnlp.408/) also modeled social interactions. The pilot alone cannot establish that a model learned a particular pair’s texting habits. |
| Does a good interpretation lead to a good reply? | The [SI-Bench preprint](https://arxiv.org/abs/2510.23182) reports a gap between reasoning and reply quality. [Fuse](https://arxiv.org/abs/2609.17496) tests recovery of motives assigned in simulation. Here, independent reviewers judge replies without assuming access to the sender’s private motives. |

## The closest challenges to novelty

[HedgeDecode](https://www.kaggle.com/competitions/kaggle-measuring-agi/writeups/hedgedecode) already includes hedges whose appropriate response changes or stays the same with history. [Lombardi and Lenci](https://aclanthology.org/2026.lrec-1.389/) already compare human and model distributions for pragmatic interpretations. [CSC](https://github.com/CoPsyN/CSC) already separates writer and observer sarcasm judgments across roles. The most useful claim to test is narrower. Does a model predict the *right amount* of reluctance while maintaining agreement and avoiding unsupported anger? Then does its next message leave the other person room to decline?

Read the [pragmatics review](evidence-pragmatics.md) for matched designs and replication caveats, the [social and emotional benchmarks](evidence-eq.md) for the closest hedge tests, and [relationship analysis](relationships.md) for what can be separated.

## What would be worth testing

1. **Selective changes.** When a competing need makes the offer sound less willing, do models become too quick to infer irritation or doubt the agreement? Compare each change against the corresponding reader votes. Some wording changes may legitimately affect all three judgments.
2. **Language specific to a relationship.** In a follow-up, keep today’s exchange fixed. Show earlier examples of the sender using “I guess” before happily following through, either with this recipient or with someone else. Match the examples for length and content. Check whether readers respond to who was involved before interpreting any model difference.

The contribution would be evidence about these contrasts in everyday texting. If reusing the no-history forecast works as well as reading the full chat, report that result. A small pilot cannot establish a general emotional intelligence ranking or a claim of priority.
