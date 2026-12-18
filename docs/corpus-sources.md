# Where to get realistic texts

Source review · 17 December 2026

**Start with [Circa](public-circa.md) and [CSC](public-csc.md) for existing votes. Use MaiChat to check how people type.** Fresh collection is deferred. The missing information is what a reader can infer about commitment, willingness and irritation from the same reply. None of the sources below supplies those three judgments together for everyday English texts between people who know each other.

## Start with MaiChat

Dao, Lai and Bell recruited people who knew each other to chat on a research platform. They offered conversation starters and allowed participants to change topics. This captures spontaneous typing in a study setting. It tells us little about how often people decline favors in their own inboxes.

| Source | What it establishes |
| --- | --- |
| [LREC 2026 paper, §3](https://aclanthology.org/2026.lrec-1.123.pdf) | The authors analyzed 42 chats involving 84 people, mostly friends and romantic partners. The paper describes research and educational use. |
| [Edinburgh DataShare release, June 2026](https://datashare.ed.ac.uk/items/7daabcd9-bb5f-4106-adc3-45e831c5577c) | Version 1.0 contains 50 chats, 100 people and 4,975 message records. Use the release counts when describing a replication. |
| [Release README, §§3–10](https://datashare.ed.ac.uk/bitstreams/1fa2c7f0-d3e1-45da-a264-446b49206e8f/download) | The text export excludes two failed deliveries. The documented fields do not label each pair’s relationship or the writer’s intent. The README records participant consent, specifies [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) and requests citation of both dataset and paper. |

For a local style check, use the `txt/` export. Count messages per turn, short replies, repeated letters, hedges, corrections and emoji. Compare distributions with the pilot by conversation so one talkative pair cannot dominate. Inspect differences before changing the pilot. A favor request and a chat about a video naturally sound different.

Leave out typing logs, discarded drafts, device details and database identifiers. A recipient would never see most of these. If distributing adapted MaiChat material, keep it separate, credit the authors, link the source and license, identify changes and share the adaptation under CC BY-SA 4.0. The paper’s relationship percentages describe its smaller sample. Never assign a relationship to an individual chat from those percentages.

## Other sources and their limits

| Source | What to borrow | Reuse decision |
| --- | --- | --- |
| [Circa paper](https://aclanthology.org/2020.emnlp-main.601/) and [dataset](https://github.com/google-research-datasets/circa) | Separate people wrote questions, answered them and interpreted the replies. The release contains 34,248 five-vote and 20 four-vote pairs. Writers avoided explicit yes/no words, so add cases where someone actually says “yeah” while sounding hesitant. | Use the annotation design. The archived README names CC BY 4.0 but links to BY-SA 4.0. Resolve that conflict before redistributing rows. |
| [SwDA-IA paper, §4](https://aclanthology.org/2022.naacl-main.345.pdf) and [authors’ repository](https://github.com/krishna-chaitanya-sanagavarapu/SwDA-IA) | Researchers compared 2,544 indirect answers in phone conversations with and without surrounding turns. The share rated “middle” fell from 28.0% to 14.9%. They included **later** turns. Hide those when testing what a recipient knows at reply time. | The linked repository showed only a README promising a future upload. The [underlying Switchboard dialogue acts](https://github.com/cgpotts/swda) lack this added answer key. Treat this as a method reference. |
| [NUS SMS paper](https://arxiv.org/abs/1112.2468) and [March 2015 release](https://github.com/kite1988/nus-sms-corpus) | Donated outgoing messages illustrate abbreviations and variation in everyday SMS. A sent message alone cannot establish the other person’s request. | Historical style reference. The paper discusses public-domain distribution, but the linked release README gives citation instructions without clear version-specific license terms. Keep rows out of the pilot. |
| [WRIME paper](https://aclanthology.org/2021.naacl-main.169/) and [license](https://github.com/ids-cv/wrime/blob/master/LICENSE) | The original study compared writers’ and readers’ emotion ratings on Japanese social posts. Keep these perspectives separate when they disagree. | Borrow the method. CC BY-NC-ND 4.0 restricts use to noncommercial purposes and does not license sharing adaptations such as translated examples. |
| [CANDOR corpus and license, §§3–8](https://huggingface.co/datasets/betterup/candor-raw#candor-corpus-license) | Unscripted video calls between strangers offer a comparison for spoken hesitation. Familiarity, voice and medium differ from friend-to-friend texts. | Skip for the pilot. Version 2.2 permits references by conversation ID and time with labels that reproduce no content. Sharing derived dialogue, including paraphrased transcripts, requires written permission. Access, service-provider, citation and removal conditions apply. |

## Optional later study with separate approval

The current public-data phase excludes recruitment and private conversations. The steps below are a design for filling missing labels if a new study is chosen.

1. **Recruit consenting pairs.** Ask friends, housemates or partners to improvise a new exchange about a small favor. Collect only sent lines and a broad, self-described relationship. Explain any model-provider processing and ask separately about publishing the exchange. Give both people a chance to remove details. Avoid inbox exports and screenshots.
2. **Vary willingness independently of the decision.** Give one writer a private situation, such as being happy to drive, agreeing despite wanting a night off, or needing to check their schedule. Let them choose the wording. Ask afterward what they meant. Keep the assigned situation, their own report and reader judgments separate. [This study elicited new texts](https://www.sciencedirect.com/science/article/pii/S2451958822000537) with a similar approach for emotion.
3. **Test how much context helps.** Show separate readers the request and answer alone, then use a different group for the same pair with earlier texts. Include examples of the person’s usual style when available. Compare a routine “i guess” with the same phrase after repeated requests. Give models and readers the same visible evidence. Follow the [annotation guide](annotation-guide.md) and keep related variations and writers together in one split.
4. **Check for overreading.** Include ordinary exchanges alongside difficult ones and report them separately. [Pollmann and Roos](https://www.sciencedirect.com/science/article/pii/S2451958825001046) found broad agreement between familiar senders and receivers on how positive or negative a message was. That leaves room for uncertainty about a specific feeling. [Research on spoken “whatever”](https://www.isca-archive.org/interspeech_2007/benus07_interspeech.pdf) shows that vocal delivery carries information a plain text lacks.

For each release, record the collection method, permissions, source version, transformations, split and number of independent pairs. Keep naturally occurring, prompted, edited and model-assisted examples distinguishable. A hand-picked collection of difficult cases measures performance on those cases. Estimating how often people misread everyday texts requires a separate representative sample.
