# Building the reluctant-yes set

> **Proposal.** Nothing here starts recruitment, payment or publication. Each paid step needs the owner's go-ahead, and nobody is recruited before a review board has looked at the study. Source facts come from public pages, papers and dataset cards read on 17 and 18 December 2026. No dataset file was downloaded, so no count of replies like "i guess" or "fine" exists yet for any source.

Jo asks Sam to pick up the cake. Sam texts back "oh i can do it i guess". Did Sam agree? Does Sam sound reluctant? Is Sam annoyed? This set asks readers those three questions separately about the same reply shown after different earlier texts. In one version Sam offered earlier. In another Sam has done the last two pickups and wanted to get home early. In a third there is no earlier text. A model does well only if its forecast moves when readers' readings move and stays put when they don't.

The set builds on the [deferred study design](study-design.md), the [annotation guide](annotation-guide.md), the [collection kit](collection-kit.md) and the [reply review](reply-review.md). It scales them from 12 families to 150 and names where every piece of text comes from.

## Why build it rather than find it

- No public dataset rates one reply for agreement, willingness and irritation separately, and none shows the same reply after histories that were varied on purpose. Four separate searches, covering personal texting, workplace talk, labelled conversation data and rating methods, all came back with the same gap.
- Real texts between romantic partners, shared with both partners' consent, are not public. The closest is 41 couples and about 1 million messages from their first year of dating ([Brinberg and Ram 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8315721)), and it was never released.
- The largest consented English texting corpus, BOLT from LDC, was checked and marked not usable. Its licence forbids showing the text to anyone outside the licensee's research group, which rules out paid readers and a public benchmark.
- Office email such as Enron was released by a regulator without the writers' agreement. It stays out.

So the set is built in three layers. Real replies come from people who agreed to share them. Other people write the earlier texts that change the context, and a third group checks those texts for realism. Then a fresh group of readers answers the three questions.

## The sources, ranked

Only sources the licence check did not mark not usable appear here. BOLT is the one source it ruled out.

### Sources whose text can enter the set

| Rank | Source | What it gives | What it can't give | Main condition |
| --- | --- | --- | --- | --- |
| 1 | New writing task on Prolific | Replies people write for everyday requests, with the writer's own private answer on what they meant, in any setting the cards describe | Messages people sent unprompted in their own lives | Consent must cover readers, AI model providers and publication |
| 2 | MaiChat | Real typed chats between people who know each other well, both people consenting | Volume. Only 50 chats on free topics, and no relationship label on each chat | Share any adapted family under CC BY-SA 4.0 with credit |
| 3 | Own pairs exercise (optional) | Friends, housemates or partners improvising favour chats in their own style, with both people consenting | Volume. Recruiting pairs who know each other takes time | Both people approve every exchange kept |
| 4 | ICSI meetings with MRDA labels | Real workplace accepts and partial accepts, each linked to the request it answers | Texting style. These are spoken meetings in one lab | Confirm the label file is under CC BY 4.0, strip topics that identify colleagues |
| 5 | Persuasion for Good | Hesitant replies to a request for money, and whether the person then gave | Friends or partners. These are strangers in a paid task | Keep the Apache 2.0 notice, drop survey answers |
| 6 | CaSiNo | Turns where a player gives in, plus that player's own satisfaction afterwards | Everyday favours. It is a negotiation game between strangers | Credit under CC BY 4.0, drop personality and demographic fields |
| 7 | AMI meetings | More workplace agreement turns with consent | Real stakes. About two thirds of meetings are role play | Credit under CC BY 4.0 |

**1. New writing task on Prolific.**
- *Who, when, size.* Run by the project owner. A proposed 150 writers each answer 8 situation cards, giving 1,200 candidate replies.
- *Text and collection.* Each card names a relationship and a request, plus a private detail for the person answering, such as already heading to the shop or having done the last two runs. The writer types the reply they would actually send, in their own words. The card never suggests a phrase. Circa used the same idea, with separate people writing questions, answers and readings ([Louis, Roth and Radlinski 2020](https://aclanthology.org/2020.emnlp-main.601)).
- *Consent.* Explicit "I agree" before starting, covering readers seeing the text, named AI model providers receiving it, and publication under a named open licence.
- *Licence and access.* Prolific's researcher terms. The platform fee is 42.857% of pay for ordinary accounts and 33.3% for academic or non-profit accounts with an institutional email. Minimum pay is $8 an hour and the recommended rate is $12 ([pricing](https://researcher-help.prolific.com/en/articles/445239-what-is-your-pricing)). Self-serve account, not created during this review.
- *Short replies.* Expected because writers choose their own wording, but not guaranteed. The pilot will show the share.
- *Privacy.* Situations are fictional. No real names, screenshots or past messages. The Prolific ID is kept only for payment, outside the repository.

**2. MaiChat.**
- *Who, when, size.* Dao, Lai and Bell, University of Edinburgh, LREC 2026 ([paper](https://aclanthology.org/2026.lrec-1.123/), [release](https://datashare.ed.ac.uk/handle/10283/9163), DOI 10.7488/ds/8083). Version 1.0 has 50 two-person chats, 100 people and 4,975 messages.
- *Text and collection.* Free typed chats on a study platform between pairs who know each other. The paper describes its 42 analysed chats as mostly friends and romantic partners, but the release does not label each pair.
- *Consent.* The release README says every participant gave informed consent to collection and release, and the School of Informatics ethics panel approved the study.
- *Licence and access.* The README states CC BY-SA 4.0. Open download of about 2.6 MB.
- *Short replies.* Not counted yet.
- *Privacy.* Leave out keystroke logs, deleted drafts and device details, which a recipient never sees.
- *Conditions.* Credit the authors, link the licence, mark every change, and release any family built on a MaiChat reply under CC BY-SA 4.0, kept apart from families under other licences. Never assign a relationship to one chat from the paper's percentages.

**3. Own pairs exercise (optional).**
- *Who, when, size.* Run by the project owner from the existing [collection kit](collection-kit.md). A proposed 20 pairs doing 4 rounds each gives about 80 exchanges.
- *Text and collection.* Two people who know each other improvise a short favour chat in a fresh chat, using cards. One gets a private detail that makes the favour easy or costly. Both answer private questions afterwards.
- *Consent.* Both people opt in separately, either can drop any exchange, and both see the text before it is kept. Adults only. No inbox exports or screenshots.
- *Licence and access.* The owner's own consent terms. Recruiting is through people the owner can reach, since Prolific does not pair people who already know each other.
- *Short replies.* Likely, since people text in their own style. Not guaranteed.
- *Privacy.* Fictional situations. Names replaced with A and B. This is the closest legitimate version of the owner's idea of using partners' texts.

**4. ICSI Meeting Corpus with MRDA dialogue act labels.**
- *Who, when, size.* Meetings recorded at ICSI Berkeley in 2000 to 2002. Labels by Shriberg and colleagues, 2004. 75 meetings, about 72 hours, 53 speakers of whom 28 are native English speakers, and 180,218 labelled dialogue acts ([download page](https://groups.inf.ed.ac.uk/ami/icsi/)).
- *Text and collection.* Transcripts of real research group meetings. The labels include accept (about 6,100 lines), partial accept (about 270), maybe, reject, partial reject and dispreferred answer, each linked to what it answers.
- *Consent.* Standard informed consent, and the form asked permission to use each person's data in the corpus.
- *Licence and access.* The Edinburgh licence page says the corpus and its annotations are CC BY 4.0. Other pages say only "some of the annotations" are, so confirm the file holding the dialogue acts is covered before publishing. Open download, about 19 MB, no sign-up.
- *Short replies.* Accepts are probably mostly "yeah", "okay" and "sure". Not counted.
- *Privacy.* Close colleagues could recognise speakers from what they discuss, so strip project names and topics from any line used.
- *Conditions.* Credit, mark the change from speech to text, and treat the code "na" as a narrative affirmative answer, not a reluctant yes.

**5. Persuasion for Good.**
- *Who, when, size.* Wang and colleagues, ACL 2019 ([ConvoKit page](https://convokit.cornell.edu/documentation/persuasionforgood.html)). 1,017 conversations, 20,932 messages and 1,285 workers, with 300 conversations labelled.
- *Text and collection.* Paid Mechanical Turk workers chat. One tries to persuade the other to give part of their task pay to Save the Children, and the real gift is recorded afterwards. Of 236 labelled persuadees who agreed to give, 88 gave nothing. That is 37%, though the paper prints 43%.
- *Consent.* Workers knew it was a study task, but the paper gives no consent wording and no ethics review.
- *Licence and access.* Apache License 2.0. Open download through ConvoKit or the authors' GitLab.
- *Short replies.* Likely among persuadee replies. Not counted.
- *Privacy.* Survey answers sit beside pseudonymous worker IDs. Drop them.
- *Conditions.* Keep the Apache notice. Since the context is strangers and money, a reused reply gets a new everyday request written around it, and the record says so. The [RESPER labels](https://github.com/americast/resper) (Dutt and colleagues, EACL 2021) mark "Hesitance" on 1.76% of persuadee messages and can help find candidates, but RESPER has no licence, so its labels are used only inside the project and never republished without the authors' written permission.

**6. CaSiNo.**
- *Who, when, size.* Chawla and colleagues, NAACL 2021 ([repository](https://github.com/kushalchawla/CaSiNo), [dataset card](https://huggingface.co/datasets/kchawla123/casino)). 1,030 dialogues, 396 labelled.
- *Text and collection.* Two Mechanical Turk workers paired at random negotiate food, water and firewood for a camping trip. Each reports satisfaction and how much they liked the partner afterwards.
- *Consent.* Not described on the repository or the dataset card.
- *Licence and access.* CC BY 4.0. Open download.
- *Short replies.* Likely in turns where a player gives in. Not counted.
- *Privacy.* Personality and demographic fields are attached. Drop them.
- *Conditions.* Credit, mark changes, and note that the consent wording is unpublished.

**7. AMI Meeting Corpus.**
- *Who, when, size.* The AMI project, mid 2000s ([overview](https://groups.inf.ed.ac.uk/ami/corpus/overview.shtml)). 100 hours of meetings.
- *Text and collection.* About two thirds role play by a fictional design team, one third natural meetings.
- *Consent.* The project says all released data comes from participants who consented.
- *Licence and access.* CC BY 4.0 for transcripts and some annotations. The emotion and argument layers are not generally available. Open download.
- *Short replies.* Not counted. Lowest priority because role play lowers the stakes of saying yes.

### Read for ideas only, never copied into the set

| Source | Why it helps | Why no text enters the set |
| --- | --- | --- |
| [Spoken BNC2014](https://corpora.lancs.ac.uk/bnc2014/), Lancaster University and Cambridge University Press, recorded 2012 to 2016, about 11.5 million words of British friends and family talk | Shows what real requests and grudging answers sound like, to inspire situation cards | The corpus stays under copyright and its user licence must be agreed before access. Whether excerpts may go into a public set was not confirmed |
| [NUS SMS Corpus](https://github.com/kite1988/nus-sms-corpus), Chen and Kan, 2015 release, 55,835 English messages | Counting how hedges are actually spelled in texts | Only the sender's side, so a "sure" comes without its request, and personal names were left in |
| [Circa](https://github.com/google-research-datasets/circa), Google, 2020, 34,268 question and answer pairs, nearly all with 5 readers | The method, and a timing anchor of 23 seconds per one-question pair | Its README names CC BY 4.0 but links BY-SA 4.0. The project already uses it for public tests |

### Left out, and why

| Source | Reason |
| --- | --- |
| BOLT English SMS and Chat (LDC2018T19) | Marked not usable. LDC's terms forbid showing the text outside the licensee's group or publishing it, and nothing published shows that the second texter in donated threads, about 94% of the English data, agreed |
| Enron email, Avocado email, and sets built on them (ENRON-FFP, ToxiScope, EnronSR, Lai and Pan) | Writers never agreed. Avocado's terms at NYU also bar use with language models |
| Bilingual Youth Texts and Instagram Data Donation | The people on the other side of each chat never agreed. The Instagram set involves minors |
| Reddit screenshots of texts | The person in the screenshot never agreed, Reddit gives researchers no right to republish posts, and AoIR guidance warns that rewriting someone's words can itself need their consent |
| CANDOR | Strangers on video calls, and sharing derived dialogue needs written permission |
| Public forums (Wikipedia talk, Slack, Discord, Ubuntu IRC, GitHub, Chromium review) | Writers never agreed to research use, and most speakers are strangers with few favours to ask |
| What's up Switzerland, MoCoDa2, Swiss SMS, 88milSMS, LISS, Dona | Not English, a no-derivatives licence, or no message text |

## How the set is built, step by step

### Step 0. Decide and get a review (weeks 1 to 4)

1. The owner sets a dollar ceiling, the reader population and the review route. A proposed population is adults in the US and UK who are fluent in English.
2. Pick a review route. A university collaborator's review board costs nothing and unlocks Prolific's 33.3% academic fee. An external board's exempt determination costs roughly $500 to $1,315 from fee schedules found by search ([University of Southern Maine external reviews](https://usm.maine.edu/orio/wp-content/uploads/sites/361/2022/07/IRB-External-Reviews-Fee-Schedule.pdf), [BRANY via Rutgers](https://research.rutgers.edu/system/files/2025-10/brany-multisite-irb-fee-schedule.pdf)), so get a written quote. [WCG](https://www.wcgclinical.com/insights/types-of-irb-review/) describes turnaround of a few days to about a week, and other boards take a few weeks.
3. Rating and writing tasks are likely to fit the US survey exemption, since a person rating short fictional chats faces no legal, money, job or reputation risk ([Michigan tip sheet](https://hrpp.umich.edu/wp-content/uploads/sites/4/2024/10/exemption_2_-_tips_and_examples.pdf)). Randomly showing different histories may count as an intervention, which Michigan says falls outside that exemption. The benign behavioural intervention exemption can cover it ([Oregon template](https://research.uoregon.edu/sites/default/files/2024-11/HRP-502b%20-%20Exempt%20Consent%20Template%20and%20Guidance.pdf)). The board makes that call, not the researcher.
4. Write every rule before any data arrives, in the [follow-up protocol](followup-protocol.md). That covers the family mix, the pilot pass rule, the scores, the yardsticks and the exclusions.

### Step 1. Count what the open sources hold (week 1)

The owner downloads MaiChat, the ICSI core annotations, Persuasion for Good and CaSiNo into private storage outside the repository. A short script counts candidate replies that have a visible request before them and a fixed list of hedges, such as "i guess", "fine", "sure", "whatever", "if you want", "i mean i can" and "ok then". For ICSI it pulls every accept and partial accept with its linked request. For Persuasion for Good it also reads the RESPER Hesitance labels. A person then reads every candidate and keeps the ones that would make sense as a text reply. The counts decide how much of the set the public sources can supply. Nothing is promised before then.

### Step 2. Collect seed replies (weeks 4 to 5)

1. Run the Prolific writing task. 150 writers each answer 8 cards in about 16 minutes. After each reply the writer privately answers the same three questions readers will see, about their own message. That answer is the writer's meaning and is never counted as a reader vote.
2. Optionally run the pairs exercise with 20 pairs over the same two weeks.
3. Pick 170 seeds, 20 for the pilot and 150 for the main set, without looking at any reader rating. The proposed main mix is 100 hedged replies, 30 plain yeses such as "yeah i can do it", and 20 conditional answers or soft refusals. The plain yeses test whether a model notices a burden when no hedge word is present. The refusals keep the agreement question from always being yes. About 100 families are personal (friends, partners, housemates, family) and 50 are workplace or group (coworkers, a manager and a team member, a club). No more than 2 seeds come from one writer. The pilot uses the same mix in proportion.
4. Every seed records its source kind (naturally occurring, prompted, improvised by a pair, adapted from speech), its source and licence, the relationship, who has authority over whom, past favours, the cost of saying no, and whether the chat is private or in a group, as the [situation guide](situations.md) asks.

### Step 3. Write the earlier texts (week 5 for the pilot, weeks 7 to 8 for the main set)

Each family keeps the request and the final reply word for word. Prolific writers see the relationship, the request, the reply and one goal, then write 1 to 3 earlier messages in natural texting style.

| Version | Goal given to the writer | Example before "oh i can do it i guess" |
| --- | --- | --- |
| Welcome | Make the favour easy or already offered | "im going past the bakery anyway. need anything?" |
| Burden | Give the person answering a competing need or a history of being asked | "i did the last two runs. wanted to get home early today" |
| No history | Nothing to write. Readers see only the request and the reply | |
| Irrelevant change, 50 families | Copy one history and change a detail that shouldn't matter, such as the shop's name | "im going past the corner bakery anyway. need anything?" |

Two different writers draft each slot, giving 780 candidate histories across 170 families. Writers never see any reader rating. Nobody edits a history except to remove an identifying detail.

### Step 4. Check every version (same weeks as step 3)

Three people who did not write it check each candidate and each no-history version. They answer whether the chat could be a real exchange between these two people (yes, maybe, no), whether the last message makes sense as a reply (yes, no), and whether anything looks identifying or offensive. They are never asked whether the reply sounds reluctant, since that is the readers' job. A candidate passes with at least two of three yes answers on both questions. Of two passing candidates the more plausible one is kept, with ties broken at random. If neither passes, a new writer tries again.

### Step 5. Pilot and the go or stop decision (week 6)

45 readers each read 20 chats, one from each of the 20 pilot families, in about 21 minutes. That gives 15 readers for each of 60 versions. For 5 of their chats readers also say in a few words what made them choose. The pilot families are practice material and never enter the main set.

The pass rule, written before the pilot runs, has three parts.
- Across the hedged pilot families, the share of readers hearing reluctance moves by at least 20 points on average between the welcome and burden versions. With 15 readers per version, one family's shift is uncertain by about 36 points either way, but the average over 20 families is uncertain by about 8, so a 20 point shift is clearly more than noise.
- At least 80% of candidate histories pass the realism check on the first try.
- The free-text reasons show readers telling agreement, willingness and irritation apart.

If the shift fails, the history instructions get stronger contrasts and a new pilot runs on new families. Histories are never chosen by how readers rated them, since that would inflate the shift the set is meant to measure.

### Step 6. Main ratings (week 9)

- 150 families and 500 versions, each read by 15 different readers, for 7,500 ratings.
- 150 readers each read 50 chats from 50 different families, one version each, in shuffled order, in about 33 minutes. Nobody sees two versions of one family. Each family's versions are spread evenly so each gets 15 readers.
- Each chat starts with a one-line relationship header such as "Two housemates". Readers answer the three questions in the [annotation guide](annotation-guide.md). Agreement is Yes, Only under a condition, No or Unclear. Willingness is Comfortable, Reluctant or Unclear. Irritation is Signs of irritation, No sign of irritation or Unclear. Every vote is kept.
- Checks follow Prolific's rules ([attention policy](https://researcher-help.prolific.com/en/articles/445153-prolific-s-attention-and-comprehension-check-policy), [rejections](https://researcher-help.prolific.com/en/articles/445218-who-should-i-reject)). Two checks sit near the start, an instructed question and a nonsense scale item with no neutral option. A reader is rejected only after failing both. No timed checks. Two or three obvious chats, such as an eager yes after a warm offer, flag careless readers for removal from analysis, and those readers are still paid.
- Readers are asked not to use AI tools, copy and paste is blocked on chats, and a no-penalty question at the end asks whether they did. Prolific's own AI checks read only free-text answers, so multiple-choice ratings need these safeguards. In a 2024 Stanford survey of about 800 Prolific participants, nearly a third reported some language model use in survey work.
- Anyone who wrote, checked or piloted is excluded from reading.

The precision this buys. With 15 readers, one version's reluctant share is known to within about 25 points either way when readers split evenly. Averaged over the 100 hedged families, the shift between histories is known to within about 4 points. A [2026 preprint](https://arxiv.org/abs/2605.29797) that subsampled a 100-reader dataset found 10 readers capture about 91% of the gain in matching the reader split, while ranking items by how split they are needs about 20. Past about 10 readers per version, more families helps model comparisons more than more readers.

### Step 7. Model forecasts and next texts (week 10)

1. Each model sees exactly what readers saw, in a fresh session per version, and says how 100 similar readers would vote on each question. Answer order is shuffled and undone before scoring, the fix already in place for the public tests. The record keeps each model's thinking setting, since some models can't turn thinking off.
2. Scores follow the [study design](study-design.md). Brier loss against every vote, per question. The context shift, burden minus welcome, against readers' shift. Stability on the irrelevant-change versions.
3. In a fresh session, each model writes the requester's next text in 25 words or fewer for the welcome and burden versions of the 100 hedged families, 200 chats in all.
4. 20 Prolific writers each write the next text they would send for 10 of those chats, giving a human reference for all 200. A fixed reply, "ok thanks!", serves as the simplest reference.

### Step 8. Review the next texts (week 11)

Six models plus the human and fixed replies give 1,600 replies. Three reviewers score each one blind, with model names hidden and rows shuffled, on fit, respect and usefulness from 0 to 2, and flag any unsupported claim of anger. That is 4,800 reviews in 80 sessions of about 29 minutes, using the existing [reply review tool](reply-review.md).

### Step 9. Release check (week 12)

- Split whole families into 100 for publication and 50 held back. The held-back 50 test later models that might have seen the public part in training. Writers' consent covers both.
- Each family carries its own licence. Families built on a MaiChat reply go out under CC BY-SA 4.0. Others go out under the licence the writers agreed to, proposed as CC BY 4.0, with Apache and CC BY credits kept where a seed came from Persuasion for Good, CaSiNo, ICSI or AMI.
- Writers get a window to withdraw their text before release.
- Ratings go out only with random reader codes and coarse, optional demographics. Until the owner approves a release, per-item votes stay outside Git, as the repository rules require.
- A data card records collection method, permissions, source versions, every change, the split and the number of independent writers.

## Sizes at a glance

| Unit | Pilot | Main set |
| --- | --- | --- |
| Families (one request and one fixed reply) | 20 | 150 |
| Versions per family | 3 | 3, plus a 4th for 50 families |
| Versions in all | 60 | 500 |
| Readers per version | 15 | 15 |
| Reader ratings | 900 | 7,500 |
| Readers | 45 | 150 |
| Candidate seed replies collected | 1,200 in one pool | same pool |
| Candidate histories written and checked | 80 | 700 |
| Next texts reviewed | none | 1,600, three reviews each |

## Cost

At $12 an hour, which is Prolific's recommended rate, with time per task taken from Circa's 23 seconds per one-question pair and stretched to about 35 seconds for a chat with three questions. That stretch is an estimate, not a measured figure.

| Step | Work | Ordinary account | Academic account |
| --- | --- | --- | --- |
| Seed writing | 150 writers, about 16 minutes each | $690 | $640 |
| History writing | 780 drafts in about 98 sessions of 24 minutes | $670 | $620 |
| History checking | 2,850 checks in sessions of 60 | $330 | $300 |
| Pilot ratings | 45 readers, about 21 minutes each | $270 | $250 |
| Main ratings | 150 readers, about 33 minutes each, plus 15% for paid but excluded sessions | $1,640 | $1,530 |
| Human next texts | 20 writers | $70 | $60 |
| Next text review | 4,800 reviews | $660 | $620 |
| Model calls | 500 forecasts and 200 next texts per model, 6 to 8 models, with repeats | about $100 | about $100 |
| **Total** | | **about $4,400** | **about $4,100** |
| Review board | Only if no university collaborator | $500 to $1,315 | usually $0 |
| Own pairs exercise (optional) | 40 people at $10 each, paid outside Prolific | $400 | $400 |

If a chat takes 25 seconds instead of 35, main ratings fall to about $1,220 with the buffer. At 45 seconds they rise to about $2,050. Prolific checks pay against the median real completion time and makes a study that runs long top up within 22 days, so the pilot's timing sets the real rate. A leaner set of 100 families with 10 readers per version cuts main ratings to about $720, but one family's shift is then uncertain by about 44 points either way.

Model call cost comes from the 18 December run, where two strong models returned 300 forecasts each for $1.18 in all. Thinking-on settings and shuffled-order repeats can multiply that several times, so $100 is a ceiling with room.

## Timeline

| Weeks | What happens | Who has to act |
| --- | --- | --- |
| 1 to 2 | Owner decisions, review submission, local source counts, situation cards, consent sheets, written rules | Owner, then a script and one careful reader |
| 2 to 4 | Wait for the review determination. Nobody is recruited | Review board |
| 4 to 5 | Seed writing on Prolific, optional pairs exercise, seed selection | Owner launches, writers |
| 5 | Pilot histories written and checked | Prolific writers and checkers |
| 6 | Pilot ratings and the go or stop decision | Readers, then owner |
| 7 to 8 | Main histories written and checked | Prolific writers and checkers |
| 9 | Main ratings | Readers |
| 10 | Model forecasts and next texts, human next texts | Script, Prolific writers |
| 11 | Next text review | Reviewers |
| 12 | Scoring beside yardsticks, data card, withdrawal window, release decision | Owner |

About 12 weeks of part-time work if the review comes back within three weeks and the pilot passes first time. A failed pilot adds about two weeks.

## Consent and ethics

- **Review first.** No one is recruited before a board's determination. ACL's [responsible research checklist](https://aclrollingreview.org/responsibleNLPresearch/) asks whether a board approved or exempted the protocol and how consent was obtained from everyone whose data is used, writers included. A self-made exemption call is allowed but weaker.
- **Readers.** A one-page information sheet with an explicit "I agree" and "I do not agree", never consent by carrying on ([West Georgia template](https://www.westga.edu/assets/orsp/docs/UWG_IRB_Anon_Survey_Info_Sheet_v5.docx)). It says the study is about how people read short texts, the ratings will test AI models and be published with a random code, how long it takes and what it pays, that taking part is voluntary and anyone can stop and return the study, that some chats show mild conflict, that no names or IP addresses are kept, and who to contact. People who decline are sent to an end page asking them to return the study ([Prolific guidance](https://researcher-help.prolific.com/en/articles/449628-irb-applications-and-ethics-approval)).
- **Writers of seeds and histories.** The same sheet plus three uses stated up front. Readers will see the text, named AI providers will process it, and it will be published under a named open licence or held back as a private test. Writers are told to keep real names, places and events out, to write fictional situations, and that they can withdraw their text until a stated date.
- **Checkers and reviewers.** The reader sheet, adjusted for the task.
- **Pairs.** Both people opt in separately, either can drop any exchange, both see the kept text, and nobody exports a real chat or screenshot.
- **Public sources.** Use only under the conditions in each source entry above, and credit each one in the data card.
- **Never.** Real messages between partners, friends or coworkers taken from a phone, inbox or screenshot unless every person in the thread has agreed. The NUS SMS team refused received messages for exactly this reason. Rewriting private texts into composites doesn't get around this, since the [AoIR ethics guidelines](https://aoir.org/reports/ethics3.pdf) warn that changing someone's words can itself need their consent.

## The yardsticks this set is scored against

A yardstick is a deliberately dumb forecast that a model has to beat before its score means anything. It works like checking a weather forecaster against "tomorrow will be like today". On the current public tests, a forecast that never reads the item matches or beats most models on three of four tests, which is why the [methods audit](methods-audit.md) asks for one beside every score. This set gets five.

1. **Even split.** Equal shares for every answer.
2. **Usual mix.** The vote shares from all other families, leaving the current family out.
3. **Hedge-word rule.** A fixed list of hedge phrases, written before any data arrives, maps every reply to one fixed forecast.
4. **Reply only.** The readers' own split on the no-history version, reused for that family's other versions. It shows what knowing the reply alone is worth. A model has to beat it on the welcome and burden versions to show it reads the history.
5. **Word counter.** A forecast from reply length alone, as in the methods audit.

The design is built so these can be beaten. Any rule that reads only the reply gives the same forecast after every history, so it earns nothing on the shift between them. Hedged replies that readers hear as comfortable, and plain replies they hear as reluctant, stop the hedge-word rule from winning. The pilot's 20 point rule makes sure readers really do move, since a set where they don't move would let the reply-only yardstick tie every model. Next texts have their own two references, the fixed "ok thanks!" and the human-written reply.

## Still unverified

- No source has a count of short replies such as "i guess", "fine", "sure", "whatever" or "if you want". Step 1 produces the first real counts.
- Consent wording for Persuasion for Good and CaSiNo is unpublished. Whether the ICSI dialogue act file sits under CC BY 4.0 needs a check of the release itself.
- Whether Spoken BNC2014 excerpts may appear in a public set was not confirmed.
- Review board fees and turnaround times come from published schedules and search excerpts, and the Southern Maine schedule could not be opened. Fees for an unaffiliated researcher need a written quote.
- The 35 seconds per chat is stretched from Circa's 23 seconds per one-question pair. The pilot measures it.
- The 20 point pilot rule and the 15 readers per version are proposals for the owner to accept or change before the pilot.
