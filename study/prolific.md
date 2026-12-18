# Prolific listing, draft

> **DRAFT. Not posted, and it can't be until an ethics board has reviewed the study (T-080).** This is the listing for the reader ratings in the [reluctant-yes set plan](../docs/new-set-sources.md), the practice round (T-084) and the main ratings (T-087). Prolific's rules below were read on its help pages on 18 December 2026 and change from time to time, so reread them before launch. Every number comes from `python3.12 -m study.power`, which uses the plan's guess of 35 seconds a chat until the practice round measures it.

## Before it can go live

- The owner has given Path H a go and a ceiling (T-075) and picked the account type. The academic fee needs an institutional email.
- A board has approved or exempted the study, and its name and reference number are in the [information sheet](consent.md) (T-077, T-080).
- The STUB chats in the [draft rating page](rating_form.html) are replaced by real families, each request and reply written or donated with consent and each history written and checked by other people (T-081 to T-083).
- The page is rebuilt in the chosen survey tool, and a test run shows it keeps the Prolific ID only in a payment table, apart from the answers.
- The pass rule for the practice round, and for the main round the exclusion rules and analysis, are committed to [the follow-up protocol](../docs/followup-protocol.md) before any rating arrives (T-086).
- The completion code and the return page for people who decline are set.

## What participants see

**Title.** How do short text messages come across?

**Description.** Read short chats between two people, like texts between friends, family or coworkers, and answer three quick questions about the last message in each. Did the person agree? How willing do they sound? Do they sound irritated? There are no right or wrong answers except two attention questions at the start. Please answer on your own, without AI tools. Your answers will be compared with how AI models expect people to read the same chats.

**Content note.** Some chats show mild annoyance. None involve sensitive topics.

## The two studies

| | Practice round, T-084 | Main ratings, T-087 |
| --- | --- | --- |
| Places | 45 | 150, topped up when the exclusion rules leave a version short of 15 kept readers |
| Chats per reader | 20, one from each practice family, plus a few words on what made them choose for 5 | 50, from 50 different families |
| Expected time | about 21 minutes | about 33 minutes |
| Reward at $12 an hour | $4.14, listed as $4.20 | $6.64, listed as $6.70 |
| Cost with Prolific's fee, ordinary account | about $266 | about $1,635, including 15% more sessions for the top-up |
| Cost with the academic fee | about $248 | about $1,526 |

Listing the rounded rewards adds about 1% to each cost. Each reader sees one version of each family they read, in a shuffled order, and never two versions of one family. `study/stub_ratings.py` deals the sessions that way, and the main round's chats are dealt so every version gets 15 readers.

## Who can take part

- Adults 18 or older, living in the US or the UK and fluent in English. The country list is the plan's proposal and the owner's decision.
- Not anyone who wrote seed replies or histories, checked histories, or read in the practice round. Use Prolific's setting that excludes participants of earlier studies.
- A minimum approval rate is not in the plan. Leave it off unless the owner adds one in T-086, since a high bar narrows who reads.
- Phones and computers both work on the draft page at phone width. The practice round records the device so the main round can decide.

## Attention checks, within Prolific's rules

Prolific allows two kinds of attention check, an instructed question that tells people exactly what to choose and a nonsense statement with one objectively correct side. A nonsense statement uses a scale with no neutral middle, and answering on the wrong side is a fail. Checks may not be timed or rely on memory, and they go at the start. In a study of 5 minutes or longer a participant can be rejected only after failing two checks, and an instructed question plus a nonsense statement can make up the two.

This study uses exactly that.

- **Two checks at the start.** "This question checks attention. Please choose Strongly disagree." and "I eat breakfast on the moon most mornings.", each on a four-point scale from Strongly disagree to Strongly agree. The second passes on either disagree answer.
- **Rejection only after failing both.** Nobody is rejected for failing one. Whether a reader who fails both is rejected or screened out with a partial reward is the owner's call in T-086. Prolific allows either.
- **Obvious chats are not checks.** Three chats with an obvious answer, such as an eager yes after a warm offer, flag careless readers. Missing two of them leaves a reader out of the analysis, never out of pay.
- **No comprehension check.** The task can be done without one. If one is added, Prolific requires two tries, a way to reread the instructions, and no rejection for failing it.
- **AI use.** Readers are asked not to use AI tools, copying from the chats is turned off, and a question at the end, with no effect on pay, asks whether they did. The plan found that Prolific's own AI checks read only free-text answers, so these safeguards cover the multiple-choice ratings.
- **Never grounds for rejection.** One failed check, speed alone except Prolific's "exceptionally fast" rule, missed obvious chats, the AI-use answer or anything written in a reason box.

## Pay

- Prolific's recommended minimum is $12 or £9 an hour, and its absolute minimum is $8 or £6. Rewards here are set at the recommended rate.
- Prolific adds 42.857% to the rewards for ordinary accounts and 33.3% for academic or non-profit accounts with an institutional email. VAT may apply to that fee in some countries, never to the rewards.
- The practice round measures the real median time. If chats take longer than 35 seconds, the main reward goes up before launch. The plan notes that Prolific asks for a top-up when a study runs long, which was not rechecked on 18 December.

## Returns and declines

Someone who chooses "I do not agree" on the information sheet sees a page asking them to return the study, gets no reward and no penalty, and nothing about them is kept. Someone who closes the page partway returns the study the same way.
