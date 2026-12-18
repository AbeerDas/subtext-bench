# Can a model tell what a hesitant yes commits someone to?

Evidence review · 17 December 2026 · [Short overview](related-work.md) · [Pilot design](study-design.md)

**The strongest question is whether models change the right judgment when the history changes.** A housemate might take the shift, wish someone else would cover it and feel no irritation at all. Someone else might be happy to help but unable to promise until they see their schedule. Those are different readings, even if both people use “I guess.”

The [proposed pilot](preregistration.md) compares forecasts of **reader judgments of willingness**. Commitment and irritation are separate measurements. The paired changes below are exploratory tests of *why* a model did well or poorly. A forecast can fit readers even when the writer meant something else.

This review covers 27 primary studies. Numerical results come from those studies. I checked paper text, tables and the linked project pages where accessible. I did not rerun the studies or import their examples. Papers identified by a conference or journal use that published version. The preprint is marked separately. Repository links refer to the pages reviewed on the date above and can change.

## What the wording can tell us

| Primary evidence | What it supports and where it stops |
| --- | --- |
| [Caprario, *Contrastive Pragmatics*, vol. 4, §§5.2.1–5.2.2](https://doi.org/10.1163/26660393-bja10066) | This classroom corpus study found that “I guess” could signal uncertainty, soften a claim or convey reluctance. In example 7 the speaker proceeds with the activity. Spoken delivery and subsequent behavior helped the interpretation. Readers of a short text may have neither cue. |
| [Lindholm et al., *Pragmatics*, §§3, 5–6](https://www.benjamins.com/online/prag/articles/prag.20077.lin) | In recorded Finnish group meetings, staff often framed requests in terms of willingness, while clients replied in terms of what was possible. The authors examined compliance alongside reluctance. The distinction has a history in conversation analysis. Its frequency in informal English texts remains open. |
| [Lampert, Dale & Paris, AAAI workshop 2008, Tables 1–2](https://cdn.aaai.org/Workshops/2008/WS-08-04/WS08-04-008.pdf) | On two different email samples, three-way agreement on commitments rose from κ = .54 to .74 after the authors clarified how to label conditional and implicit cases. The samples changed too, so this does not isolate a causal effect of the instructions. Keep a conditional option and test its wording. |
| [Nguyen & Fox Tree, *Cognitive Research* 2025, Methods and Discussion](https://doi.org/10.1186/s41235-025-00669-8) | In a mock university forum, 245 participants rated versions of the same answer attributed to a professor, TA or classmate. Wording affected judgments differently across dimensions and roles. For example, many modifiers lowered professors’ and TAs’ professionalism ratings while classmates saw less of that pattern. The study concerns impressions of an explanation. Extrapolation to willingness to do a favor needs a separate test. |

**Design implication.** Keep “can they?”, “did they agree?” and “do they want to?” conceptually distinct. The first question can flag a schedule constraint during item review. A reader can answer the second and third differently. Use some willing but conditional replies and some definite but reluctant ones.

## Indirect answers already have strong baselines

- **[Circa, Louis et al., EMNLP 2020](https://aclanthology.org/2020.emnlp-main.601.pdf), Tables 7–9.** Separate groups wrote questions, supplied indirect replies and judged the replies. Of 34,268 pairs in the checked [release](https://github.com/google-research-datasets/circa), 34,248 have five votes and 20 have four. The paper reports that 8.0% lacked a majority under strict labels. Merging categories reduced that to 2.2%. On the matched four-class test, BERT-YN achieved **81.7% from the answer alone** and 87.8% from question plus answer. A system can do well here with little conversational evidence. For Subtext, compare the full chat with the fixed request and reply alone. Circa discouraged explicit yes/no words, while a reluctant yes can be explicit.
- **[SwDA-IA, Sanagavarapu et al., NAACL 2022](https://aclanthology.org/2022.naacl-main.345.pdf), §§3–4, Table 1.** For 2,544 questions from phone calls, the share assigned the middle label fell from 28.0% to 14.9% when annotators saw more turns. They saw three turns before **and after** the question. Later turns can settle an ambiguity the recipient faced at reply time. Hide later messages when measuring that decision.
- **[Wang, Rashid & Blanco, Findings of NAACL 2024](https://aclanthology.org/2024.findings-naacl.136.pdf), Table 3.** Across three test sets of 300 questions each, the share labeled yes ranged from 26.7% in movie dialogue to 90.0% in the air-travel set. The [project README](https://github.com/wang-zijie/yn-question-multi-domains) points to an external download. A classifier can appear strong by learning which source usually says yes.
- **[Winkler, Blaschke & Plank, LREC 2026](https://aclanthology.org/2026.lrec-1.336.pdf), Table 3 and Appendix B.** [InQA+ and GenIQA](https://github.com/mainlp/Multilingual-IQA) distinguish a middle response from insufficient context. Of the 438 parallel InQA+ cases, 79 received the former label and 24 the latter. “Unclear” in Subtext records a reader's judgment. A split between confident readers is a different observation.

## DRInQ is the closest design precedent for holding words fixed

[Arai & Ren, ACL 2026, §§3.2–4.1](https://aclanthology.org/2026.acl-long.1597.pdf#page=4) held each **question** fixed and changed the situation around it. They began with 30 human-written questions, expanded to 300 using GPT-4o and generated scenarios guided by 23 possible communicative intentions. Five answer choices included interpretations that could fit the same words elsewhere. Of the items shown to 62 screened annotators, 819 met a four-of-five agreement rule. The authors selected 400 difficult items, partly on disagreement with models or the generated interpretation.

[Table 2, PDF p. 6](https://aclanthology.org/2026.acl-long.1597.pdf#page=6) reports the following **selected** results on those 400 items. Both prompts used examples. The explanation condition also requested a justification.

| System | Standard few-shot accuracy | With explanation |
| --- | ---: | ---: |
| OpenAI o3 | 67% ± 2 | 67% ± 3 |
| Claude Sonnet 4.5 | 65% ± 1 | 62% ± 2 |
| GPT-4o | 62% ± 3 | 63% ± 3 |
| GPT-5 Mini | 56% ± 5 | 62% ± 6 |
| Human average as printed | 88% ± 10 | — |

**How to read those numbers**

- Model spreads are standard deviations in percentage points over three runs, resampling three of six demonstrations. [Appendix Table 8](https://aclanthology.org/2026.acl-long.1597.pdf#page=15) gives separate item-bootstrap 95% intervals. For o3 the standard-prompt interval is 61–71%. A two-point difference is poor evidence for a ranking. Read the human row as a separate reference.
- Selection favored clear human consensus and difficult model cases. The reported human average cannot establish the accuracy of an independent group on ordinary messages. The 67% agreement between the generated and consensus labels in §3.7 is a **different statistic** from o3’s 67% accuracy.
- The introduction describes GPT-4o at 76% and humans at 89% on a challenging subset. Section 4.1 repeats 89% for humans. Tables 2 and 8 print 62% or 63% for GPT-4o and 88% for humans. Use the labeled tables for this comparison. The Qwen2.5-72B means are 56% and 57% in Table 2 versus 20% and 21% in Table 8. Leave that row unresolved. Section 5 reports other prompts on the full annotated set, so its gains cannot be read directly across the hard-subset columns.
- The [release README](https://github.com/hjarai/drinq) describes [a CSV](https://github.com/hjarai/drinq/blob/main/drinq_validated.csv) of 231 items from 148 questions. The [demo](https://hironaarai.com/drinq/) also says 231. This does not identify the full 400-item test or the 819-item pool. A run on the public CSV is a separate experiment.

The method transfers well to short replies. The selection rule would undermine this study. Keep ambiguous cases, score against all reader votes and mark any deliberately difficult subset separately. Table 3 illustrates occasional overreading of hostility. Two illustrative errors cannot establish how often this happens.

## Five other tests narrow the claim

| Published work | Existing test and implication |
| --- | --- |
| [Lombardi & Lenci, LREC 2026, §§4–5, Table 3](https://aclanthology.org/2026.lrec-1.389.pdf) | They already compare **distributions** of model and human interpretations across 708 stimuli and 240 participants, 20 per group of items. Table 3 reports Pearson correlations of .1943 for indirect speech acts and .5971 for generalized conversational implicatures. They also manipulate context for some tasks. Their model probabilities come from answer choices. Asking for an explicit forecast of reader votes is a different procedure. |
| [Lombardi & Lenci, TACL 2026, Fig. 2, §§3–4](https://aclanthology.org/2026.tacl-1.111.pdf) | They hold the target utterance constant, vary who knows about an obstacle, include reduced context and test literal versus indirect readings. This directly anticipates a history swap. In a new test, knowing a favor is inconvenient may affect perceived willingness without changing the agreement. |
| [Li et al., PaCE, Findings of ACL 2026, Tables 1–2](https://aclanthology.org/2026.findings-acl.959.pdf) | PaCE pairs literal and pragmatic contexts. GPT-4o scored 84.7% in pragmatic contexts and 74.3% in literal ones overall, but the speech-act column favors literal readings by 6.9 points. Beware extrapolating the overall direction. §3.3 reports 3,125 pairs while Table 1 totals 3,215. |
| [Spinoso-Di Piano et al., ImplicatureX, EMNLP 2026, §§7.1–7.2](https://aclanthology.org/2026.emnlp-main.139.pdf) | Follow-ups weaken, strengthen or leave an inference unchanged. For joint recognition and updating, Qwen 3 32B Thinking scored 76% on synthetic conversational items and 40% on naturally occurring ones. Aggregated human ratings yielded 90% and 72%. The [repository](https://github.com/cesare-spinoso/ImplicatureX) separates the controls and results. This is a strong template for a later update task. |
| [Hong et al., EMNLP 2026, Tables 1 and 4](https://aclanthology.org/2026.emnlp-main.846.pdf) | In Chinese online comments with reconstructed history, average accuracy fell from 68.70% to 29.63% with the comment alone. Each model was scored on questions proposed by other writers. The writer mattered substantially. If using model-assisted drafts, track authorship and report human-written cases separately. |

## Sarcasm, emotion and who is reading

**The reader’s reaction and the speaker’s report can diverge.** [Jang & Frassinelli, IWCS 2025, §§3.1 and 4.2](https://aclanthology.org/2025.iwcs-main.23.pdf) examined 7,036 cases in the [Conversational Sarcasm Corpus](https://github.com/CoPsyN/CSC), with speaker ratings and four to six observer ratings. Agreement about sarcasm was higher when the speaker’s annoyance and sarcasm ratings were more congruent. A study measuring only annoyance would lose that distinction. The repository offers CSV and JSON files without demographic columns.

**More context can increase disagreement.** [Jang, Jakob & Frassinelli, FigLang 2024, Tables 1–2 and §3.2](https://aclanthology.org/2024.figlang-1.1.pdf) tested 432 responses in three conditions. The proportion classified as sarcastic from averaged ratings was 23% in isolation, 42% with short context and 46% with long context. Fleiss’ κ moved from .18 to .13 to .10. The short–long difference in the averaged analysis was inconclusive (p = .27). More people hearing sarcasm and more people agreeing are different outcomes.

**Passive aggression already appears explicitly in a benchmark.** [Chun et al., CEI, arXiv v1, February 2026](https://arxiv.org/abs/2603.09993v1) covers 300 scenarios with three annotators each. The [dataset card](https://huggingface.co/datasets/jonc/cei-benchmark/blob/main/README.md) reports 60 passive-aggression cases and κ = .22 for the emotion judgments in that category. This measures chance-corrected agreement between annotators. The [replication package](https://github.com/jon-chun/cei-tom-dataset-public) has scripts and reference outputs. The card and repository give different venue labels, so this review cites the preprint. Include innocuous hesitation to measure false alarms.

## How to test relationship-specific language

Three different sources of evidence can help readers. A speaker often writes tersely. Two friends use a particular phrase playfully with each other. Today, one friend has already covered two shifts. The pilot directly manipulates only the last kind of evidence.

- [Khattri et al., WASSA 2015](https://aclanthology.org/W15-2905/) used an author’s previous sentiment about a target to detect sarcasm. [Oprea & Magdy, ACL 2019, Tables 2–3](https://aclanthology.org/P19-1275.pdf) even tested history **without the current tweet**. Their history-only EX-W-CASCADE achieved F1 .922 on the hashtag-labeled Ptáček dataset and .478 on the manually labeled Riloff dataset. Dataset and labeling differences prevent attributing the gap to a single cause.
- [Plepi & Flek, Findings of EMNLP 2021, Tables 1–2](https://aclanthology.org/2021.findings-emnlp.408.pdf) combined history and interaction graphs. On SPIRS, BERT scored 69.9% F1 for sarcasm detection and the user-plus-tweet graph without cue tweets reached 84.2%. The [code](https://github.com/caisa-lab/sarcasm_detection) expects tweet IDs and retrieval of historical posts. Past availability of a post does not ensure it can still be retrieved.
- [Wang et al., EMNLP 2026, Fig. 3 and §3.4](https://aclanthology.org/2026.emnlp-main.1978.pdf) compared real pairs with matched artificial pairings in a visual reference game. Their agents reused similar labels even when the shared partner history was broken. A convincing response can come from generally applicable vocabulary.

**A follow-up experiment.** Keep the same sender, request, immediate circumstances and reply. Randomize whether earlier examples of the sender’s hedging involved the current recipient or another person. Match the earlier examples for topic, length and outcome. Include an unrelated-history condition. Show each reader only one version. Compare the model’s change against the readers’ change, including cases where neither moves. A shift caused by any extra text would weaken a claim about this particular relationship.

## Evidence against an easy story about failure

1. **People can read ordinary tone reasonably well on average.** [Pollmann & Roos, 2025, Studies 1–2, Tables 1 and 3](https://doi.org/10.1016/j.chbr.2025.100689) found mean sender–receiver differences within half a point on a nine-point valence scale. Among matched ratings, correlations were .33 for texts (171 pairs) and .38 for email (61 pairs). Small average bias can coexist with errors on individual messages. Recipients knew the senders. Outside raters have less information.
2. **A punctuation effect depends on the message.** [Kemp, Kovacic & Beyersmann, 2025](https://doi.org/10.1016/j.tele.2025.102241) had 200 Australian undergraduates read 30 fictional exchanges. A final period made short and medium responses sound more negative. They found no significant effect for six-to-eight-word replies. Removing a hedge can change length as well as wording. Keep punctuation fixed and include naturally terse controls.
3. **Models sometimes track human readings closely.** [Hu et al., ACL 2023, Figs. 1, 3–4](https://aclanthology.org/2023.acl-long.230.pdf) found high accuracy on several tasks alongside weaker results for humor, irony and violations of conversational expectations. Their [repository](https://github.com/jennhu/lm-pragmatics) includes prompts and query scripts. In [Qiu et al., EMNLP 2025, Fig. 4](https://aclanthology.org/2025.emnlp-main.1008.pdf), directly prompted Qwen3 32B correlated at .90 with mean human judgments in a concept game. The [code and data](https://github.com/linlu-qiu/wavelength-eval) include 40 human responses per concept pair. Neither study implies that the new cases must be difficult.
4. **Models can agree with one another more than with people.** On continuous politeness ratings, [Wang, Sun & Guo, Findings of EMNLP 2026, Appendix Table 3](https://aclanthology.org/2026.findings-emnlp.1248.pdf) report mean inter-model r = .724 versus model–human r = .385 across six prompts. Their [repository](https://github.com/rong4ivy/llm-politeness) describes a release in progress. Human readers remain the reference for perceived tone.
5. **Recognition and response can part company.** [Sieker & Zarrieß, Findings of ACL 2026, Fig. 2 and Table 1](https://aclanthology.org/2026.findings-acl.372.pdf) compared judgments and generation on matched pragmatic tasks. The relationship varied across models and tasks. Generate the next text in a fresh session and judge it separately so the interpretation prompt does not coach the reply.

## Search log and defensible scope

I searched the public web, ACL Anthology, arXiv full-text literature search, journal sites, author repositories and dataset cards through 17 December 2026. I followed paper links to releases and checked methodological details against published PDFs where available. This is a targeted review. It cannot rule out unpublished studies, missed papers or later revisions.

| Search branch and representative terms | Closest overlap |
| --- | --- |
| “reluctant compliance”, “I guess” + “reluctance”, “requests and commitments” | Separating action from willingness predates LLM evaluation. |
| “indirect answers” + “context”, “polar questions”, “indirect question answering” | History changes answer judgments. Conditional replies and explicit uncertainty already have labels. |
| “conversational implicatures” + “human distributions”, “controlled context variation”, “implicature cancellation” | Researchers have fixed wording, compared distributions and tested belief changes. |
| “author history” + “sarcasm”, “intended and perceived”, “partner-specific” | History-only and matched-partner controls already exist. |
| “passive aggression” + “benchmark”, “text messages” + “sender receiver valence”, “authority” + “hedges” | Existing work tests masked emotion, perceived tone and role effects. |

**What could be new enough to study?** In this source set I found no direct demonstration of how well models forecast *separate reader judgments of acceptance, willingness and irritation* across the same everyday English requests with crossed history and hedge changes. The useful result would show which distinctions models preserve or collapse and whether that predicts a pushy next text. If the no-history forecast performs equally well, report whether the readers also barely moved. A null effect in the reader panel and an insensitive model require different explanations.
