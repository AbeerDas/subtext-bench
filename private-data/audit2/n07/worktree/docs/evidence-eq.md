# What social and emotional benchmarks can tell us about a reluctant yes

Research review · 17 December 2026

> can you pick up the cake?
>
> oh i can do it i guess

Sam may have agreed, hoped someone else would go and felt perfectly calm. An evaluation that asks only for the strongest emotion misses all three possibilities. The [Subtext pilot](study-design.md) asks how readers **separately** judge commitment, willingness and irritation, then checks what the model would send back.

**The closest prior work already changes the context around identical hedged messages.** HedgeDecode does that to test which action a model chooses. CEI already includes passive aggression. SI-Bench and APRiL already compare social analysis with actual replies. A defensible contribution here would be to measure **which judgments change, by how much, and whether models make the same distinctions as readers**. A new set of college scenarios alone would add little.

## What counts as evidence?

| Question | Who can answer it? | What would count as a mistake? |
| --- | --- | --- |
| Did Sam intend to sound willing? | Sam, asked privately when writing | Treating the researcher’s scenario description as Sam’s own report |
| Does Sam sound willing? | Readers who see the chat | Calling the most popular answer the only reasonable interpretation |
| What should Jo text back? | Independent reviewers with the same context | Rewarding a polished reply that pressures Sam or presumes anger |
| Did the reply help Sam? | Sam after receiving it, ideally with a follow-up measure | Inferring an actual improvement from ratings of a hypothetical reply |

The first distinction follows a long tradition in [empathic accuracy research](https://pubmed.ncbi.nlm.nih.gov/1403614/). Levenson and Ruef compared observers’ continuous ratings with each target’s earlier self-ratings. [Zaki and colleagues](https://pubmed.ncbi.nlm.nih.gov/18399894/) found that how expressive the target was affected what observers could infer. The pilot’s primary outcome concerns readers. Evidence about the sender or subsequent behavior needs separate collection.

## Closest designs

### HedgeDecode · Kaggle hackathon write-up, April 2026

[Patricia Ji’s design and reported results](https://www.kaggle.com/competitions/kaggle-measuring-agi/writeups/hedgedecode) cover 114 items across nine tasks. The first 42 ask which response strategy fits, such as taking a hedge literally or asking for clarification. Another 40 keep the line fixed and vary the earlier exchange. Sometimes the appropriate action stays the same. These two groups have fixed answer keys. The last 32 test whether the model can respond tactfully without explicitly naming the speaker’s attempt to save face. Most checks are rules, with a binary model judgment for a remaining social risk.

This is a competition report. I could verify the design through the indexed author write-up, but could not verify a separate licensed item release or independent replication. The author’s execution scores average checks passed. They do not measure the percentage of people who liked a reply.

**Use here.** Include cases where readers still hear a firm yes as willingness drops, and cases where neither changes. A reply like “want me to ask someone else?” can acknowledge hesitation without declaring “you sound resentful.”

### CEI · Contextual Emotional Inference, 2026 preprint

The [v1 paper, especially Tables 3–4 and §5](https://arxiv.org/html/2603.09993v1), describes 300 written scenarios, 60 each for sarcasm, mixed signals, strategic politeness, passive aggression and deflection. Three trained readers per item choose the speaker’s primary emotion from eight options and rate pleasantness, activation and dominance. Roles and power relations are explicit. The benchmark uses majority decisions and adjudication to obtain a single reference emotion.

**The most useful result is disagreement.** All three readers chose different emotions on 94 of 300 items. In 38 of those 94 cases, they agreed on whether the emotion was positive, neutral or negative. Agreement beyond chance, measured by Fleiss’ κ, was 0.21 overall and 0.22 for passive aggression. Each subtype used its own trio of raters, so differences between subtypes may partly reflect who rated them. Low agreement can also indicate confusing instructions or ill-fitting options.

**Version caution.** The [data card](https://huggingface.co/datasets/jonc/cei-benchmark/blob/main/README.md) lists a 25% best zero-shot baseline. The [replication repository, release 1.0.2](https://github.com/jon-chun/cei-tom-dataset-base) describes a corrected v2 analysis and a script that reproduces results from archived outputs. The [arXiv record](https://arxiv.org/abs/2603.09993) available for review listed v1. The later review verified the [revised report](https://github.com/jon-chun/cei-tom-dataset-base/blob/ef39daebccc0012cef7fc6970c96fbaac7808050/reports/v2/REPORT_ANALYSIS_V2.md). See the [comparison](comparison.md) before quoting different metrics. Treat the data-card number as historical and check the archived run before comparing models. The repository lists CC BY 4.0 for data and MIT for code. Its CSVs retain individual votes.

**Use here.** Ask directly about willingness and irritation. Keep each reader’s vote. Five people choosing “unclear” is a different outcome from three confident yeses and two confident noes.

### SI-Bench · human conversations, 2025 preprint

The [paper, §§3–4 and Table 1](https://arxiv.org/pdf/2510.23182#page=7), collected 2,221 Chinese dialogues from a social networking app. Three graduate raters assessed a balanced sample of **312** dialogues for eight models. They scored five analysis dimensions, rated anonymized replies produced directly or after explicit reasoning, and broke ties by choosing a reply. The authors report Krippendorff’s α of 0.712 for agreement.

Gemini 2.5 Pro scored 9.06 on emotional attitude versus 6.99 for the human comparator. Its direct replies scored 5.94 versus 6.40 for that person. The comparator was **one** graduate student. The reasoning-first replies won fewer than half of pairwise comparisons for every model, even though some mean ratings moved the other way. For example, GPT-4o’s means were 5.07 after reasoning and 4.54 directly, with a 48.6% win rate. Average rating and frequency of winning answer different questions.

**Use here.** Start a fresh model conversation for the next-text task. Let reviewers see the messages without the model’s earlier interpretation. The [project repository](https://github.com/SI-Bench/SI-Bench) lists a JSON data file. I found no clear root license or complete evaluation runner there. Avoid copying the conversations into this repo.

### AttuneBench · participant-labeled conversations, 2026 preprint

The [v2 paper, §§4–5 and Table 19](https://arxiv.org/html/2605.21739v2), evaluates 11 models on 200 human–model conversations. **Eleven human participants contributed 2–50 conversations each.** They recorded how they felt, what the model did and what they would have preferred. An evaluated model drafts a reply before seeing the original reply. Other tasks include predicting emotion tags, judging behaviors and ranking three possible responses.

In the default setting, Opus 4.7 led the reported preference ranking measure at 0.646, yet ranked last on the first-person binary measure at 0.767. Mistral Large led that binary measure at 0.827. These numbers use different scales and questions. The order reversal matters more than the difference between the scores. A separate model judged draft quality. The composite weights emotion tracking at 24%, evaluation at 49% and conversation-wide understanding at 27%.

The [runner, scoring documentation and bundled samples](https://github.com/Thoughtful-Lab/attunebench) specify MIT for code and CC BY 4.0 for data. **Use here.** Keep separate reports for each question. Track repeat authors and readers so 200 conversations never become 200 assumed independent people. Omit sensitive profile fields from this pilot.

### APRiL · Chinese social awareness, October 2026 preprint

The [v1 paper, §§3–6 and Appendix D](https://arxiv.org/html/2610.20785v1), starts from 560 manually designed situations. A model expanded them and human reviewers refined the cases and scoring criteria. The resulting 2,196 conversations include 382 implicit-intention and 447 power-relation items. Twelve models answered independent analysis and response prompts. A judge checked specific required points and penalties, including unsupported inferences. Response scores also include length penalties.

Across the model and reasoning settings, the two rankings had a Spearman correlation of 0.511. GPT-5.1 averaged 82.57 on analysis and 37.65 on response over three runs. The response rubric had almost twice as many potential deductions per positive point. Subtracting these scores would conflate the difficulty of the rubrics with a difference in skills.

Three human evaluators independently checked outputs from four models on 40 scenarios. The primary judge’s scores correlated with mean human ratings at 0.798 for analysis and 0.874 for responses. This validates a specific check on a subset. New languages, tasks or judges need new comparisons. I could not verify the terms of the [anonymous code and data link](https://anonymous.4open.science/r/APRiL-05DE/) cited in the paper.

**Use here.** Write one example of an acceptable short reply and one clear failure per practice case. Allow other good replies. An unsupported accusation should be visible in the results even when the reply is fluent.

## What the older benchmarks teach about controls

| Benchmark and source | What was measured | Useful control |
| --- | --- | --- |
| [SocialIQA, EMNLP-IJCNLP 2019, Tables 1–2](https://aclanthology.org/D19-1454.pdf) · [AI2 dataset, CC BY 4.0](https://huggingface.co/datasets/allenai/social_i_qa) | 37,588 three-choice questions about motives, reactions and consequences. BERT-large scored 66.0% on development examples, 52.7% without context and 45.5% with answer choices alone. Chance was 33.3%. | Reuse the no-history forecast on both histories. If that does just as well, the extra messages may contribute little or the model may be ignoring them. |
| [EmoBench, ACL 2024, §§3–5](https://aclanthology.org/2024.acl-long.326.pdf) · [data and runner, MIT repository](https://github.com/Sahandfer/EmoBench) | 200 items on emotion plus cause and 200 on choosing an action, available in English and Chinese. For actions, four raters divided preference points across choices. The evaluation used five model answers per ordering and four orderings. GPT-4 base scored 59.75% and 75.50% respectively in English. The first task requires getting two decisions right. | Shuffle label order and repeat a subset. Choosing a response from a list is easier to score than writing one and may test different abilities. |
| [Fuse, September 2026 preprint, §3](https://arxiv.org/html/2609.17496v1) · [project link from paper](https://github.com/google-research/google-research/tree/master/user_mediated_social_reasoning) | 30 scenarios with two assigned motives produced 1,200 simulations and 21,600 retellings. A judge awards 1 for correct, 0 for wrong and 0.75 for abstaining. On 2,100 first messages, a vote from ten readers per item recovered the assigned motive 88% of the time. | Test whether a leading description sways predictions. Distinguish a group majority from one reader. Here “unclear” is a reader judgment, so never give it fixed partial credit. I could not verify the project’s data license. |

## EQ-Bench changed its task across releases

| Version | How it works | What transfers |
| --- | --- | --- |
| [Original paper, January 2024 revision](https://arxiv.org/html/2312.06281v2) · [legacy MIT repository](https://github.com/EQ-bench/EQ-Bench) | The original 60-item test scores distance from reference intensities for four emotions after normalizing each set to sum to ten. The paper reports a 0.97 correlation with MMLU among the models tested. The repository’s benchmark v2 expanded to 171 items and changed scoring. | Check whether performance reflects broad language ability. Keep benchmark versions distinct from paper revisions. |
| [EQ-Bench 3 methods](https://eqbench.com/about.html) · [MIT runner](https://github.com/EQ-bench/eqbench3) | 45 roleplay and analysis items. A language model grades transcripts against a rubric or compares pairs to estimate relative ratings. The rubric-only option skips the ranking step. | Save full inputs, outputs and grader decisions for review. A relative rank depends on the competitors and judge. |
| [EQ-Bench 4 runner and 120 personas](https://github.com/EQ-bench/eqbench4) · [license](https://github.com/EQ-bench/eqbench4/blob/main/LICENSE) | Sixteen-message conversations with a simulated person whose hidden state changes. Judges compare anonymized transcripts in both orders across six abilities. A Bradley–Terry model estimates relative ratings from the comparisons. Tendencies such as challenging or validating are reported separately. | Borrow the distinction between style and effectiveness. Judges can see simulated reactions and lack expert human validation. The BSD 3-Clause license includes a Commons Clause restriction on selling the software. Treat this as source-available. |

An interactive test would be useful later if the question becomes whether Jo can repair a misunderstanding over several turns. Starting with fixed histories gives every model the same evidence and avoids making a simulator’s invented reactions the answer key.

## Checks worth running before a larger study

1. **Test the language assumption.** [Caprario’s study of classroom speech](https://doi.org/10.1163/26660393-bja10066) describes multiple uses of “I guess,” including reluctant agreement. [Benus and colleagues](https://www.isca-archive.org/interspeech_2007/benus07_interspeech.pdf) found that pitch and duration help signal how negative a spoken “whatever” sounds. Text omits those cues. Include genuinely uncertain cases alongside pressured and ordinary offers.
2. **Test the shortcut.** In a [2025 study of 200 Australian undergraduates](https://doi.org/10.1016/j.tele.2025.102241), a final period made one-word and three-to-four-word texts seem more negative. The effect was statistically insignificant for six-to-eight-word messages. Hold punctuation fixed when changing history. If testing punctuation itself, vary it independently and keep the words fixed.
3. **Test the scoring target.** [DisCo, Findings of ACL 2023](https://aclanthology.org/2023.findings-acl.287/) models distributions of reader judgments. Compare forecasts against every vote with the [pilot’s Brier loss](study-design.md). Show the shift in each answer share alongside the average loss. Five votes per version make a single vote worth 20 percentage points.
4. **Test the reply rubric.** The [Geneva Emotional Competence Test manual](https://www.unige.ch/cisa/files/5015/5197/3956/The_Geneva_Emotional_Competence_Test_MANUAL_v1.0.pdf) distinguishes understanding an emotion from choosing a conflict strategy. Its items are restricted. Write original examples. Swap a polished but pushy reply for a plain considerate one and see whether reviewers notice. [Cheng and colleagues, Science 2026](https://pubmed.ncbi.nlm.nih.gov/41886588/), found that people could prefer agreeable advice while becoming less willing to repair conflicts. A popularity vote alone misses that risk.

## Search and evidence limits

This targeted review used searches for benchmark names and versions, indirect agreement, hedged conversation, passive aggression, emotion management, participant ratings and reply evaluation. I checked available paper tables and appendices against repository descriptions and data cards, including versions that differ from their abstracts or current project pages. Preprint labels refer to the versions read. I did not rerun published experiments or audit every repository file. The license notes describe what the linked projects state. Public visibility alone does not establish redistribution rights.

The numbers above describe earlier work. None are Subtext model results. This search cannot establish priority. The [related-work overview](related-work.md) covers neighboring pragmatics studies, and the [corpus review](corpus-sources.md) covers possible data sources.
