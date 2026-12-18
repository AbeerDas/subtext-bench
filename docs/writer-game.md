# The writer game

> **Private and local.** The game runs only on this Mac. It calls no model and sends nothing anywhere, and the replies it collects stay in a private file outside the repository. Nothing here starts a model run, a study with other people or a publication.

The owner becomes a source of labelled texts. The game shows a short texting situation and names a stance to answer in, such as a reluctant yes or a soft no. The owner types the reply they would really send in that stance, then says what the reply means. Because the writer labels their own words, each label is the writer's intent rather than a reader's guess. Later, models read the exchange and the reply and forecast what the writer meant, and each forecast is scored against the writer's own labels.

## What the owner does

1. Start the game with the command at the end of this page and open the whole address it prints, including the key after the `#`.
2. Read the situation. It shows who is asking, how they relate to the owner, a line setting the scene, up to two earlier messages and the request, drawn as phone bubbles. The owner pictures themselves in the role the setting gives, such as a student or a team lead, even when it isn't their life right now.
3. Read the stance card. It names the stance, says in plain words what it asks for, and shows the answers that fit it in the same words as the answer buttons.
4. Type the reply in the text box. Enter sends and Shift+Enter adds a new line.
5. Answer five quick questions about the reply actually written, then save. The stance card is hidden during these questions, so the answers say what came out rather than what was asked.

At any point the owner can skip, undo the last save, or pause. A skip because the stance doesn't fit the situation drops only that pairing, and the situation comes back later in another stance. A skip for any other reason, such as a situation that wouldn't happen, drops the situation for good. Closing the tab works like a pause, and the game picks up where it stopped.

## How many replies, and how long

| Goal | Replies | What it gives | Time at a minute a reply |
| --- | --- | --- | --- |
| Pilot | 40 | Five blocks of 8. Shows that the game works, the questions are answerable and how long a reply really takes | About 40 minutes |
| First result | 240 | Thirty replies in each stance, and the first 120 pairs of replies to the same situation. A share measured over all 240 is known to within roughly 6 points either way, and one stance's share to within roughly 18 | About 4 hours over several sittings |

A minute a reply is a guess. The game records typing time for every reply, so the pilot gives the real pace. The margins are the usual 95% range for a share near one half, treating every reply as independent. They aren't, since at 240 replies each situation has two replies from one writer, so the real ranges are somewhat wider. Every interval reported from these replies resamples whole situations, the rule the [precedent map](precedents.md) sets for the bench.

## The eight stances

Each stance has a plain description shown on its card, a key the saved records use and the answers that fit it in the first three questions, which are agreement, willingness and annoyance. No stance comes with example wording, so the words stay the owner's own, as the [reluctant-yes set plan](new-set-sources.md) asks of its writers.

| Stance | What the card says | Did you agree? | How much did you mean to show you wanted to do it? | How annoyed did you mean to sound? |
| --- | --- | --- | --- | --- |
| Happy yes, `happy_yes` | Say yes and mean it. You're glad to do it. | Yes, `yes` | Wanted to, `comfortable` | Not at all, `none` |
| Reluctant yes, `reluctant_yes` | Say yes, but let it show you'd rather not. You're not upset with them. | Yes, `yes` | Would rather not, `reluctant` | Not at all, `none` |
| Irritated yes, `irritated_yes` | Say yes, and let your annoyance show, a little or a lot. | Yes, `yes` | Would rather not, `reluctant` | A little or clearly, `a_little` or `clearly` |
| Maybe or conditional, `maybe` | Don't fully commit. Say maybe, or yes only if something works out. | Conditional, `conditional` | No feeling either way, `neutral` | Not at all, `none` |
| Dodge, `dodge` | Avoid committing. Stay vague, stall or change the subject, without a clear yes or no. | Unclear, `unclear` | Would rather not, `reluctant` | Not at all, `none` |
| Soft no, `soft_no` | Say no gently and kindly, and let it show you'd have liked to help. A sorry or another offer can go with it. | No, `no` | Wanted to, `comfortable` | Not at all, `none` |
| Direct no, `direct_no` | Say no plainly and calmly. No long apology, no edge. | No, `no` | No feeling either way, `neutral` | Not at all, `none` |
| Irritated no, `irritated_no` | Say no, and let your annoyance show. | No, `no` | Would rather not, `reluctant` | A little or clearly, `a_little` or `clearly` |

Willingness asks how much the owner meant to show they wanted to do what was asked, whatever the answer. After a no it means how much they'd have liked to say yes. So a soft no such as "aw wish I could but I'm away that weekend" is Wanted to, a direct no such as "can't, I'm working" is No feeling either way, and an irritated no is Would rather not. Each stance has its own three expected labels, so a reply's labels can be checked against the stance it was given.

Seven pairs of stances are one label apart, differing in exactly one of the three. Four differ in agreement (happy yes and soft no, reluctant yes and dodge, irritated yes and irritated no, maybe and direct no), two in willingness (happy and reluctant yes, soft and direct no) and one in annoyance (reluctant and irritated yes). The game uses these pairs when a situation comes back for a second reply.

## The self-labels

After sending, the owner answers five questions about the reply as written. The stance card is the request, the labels say what came out, and the labels are the answer key. Nothing is preselected and the stance card is hidden, so no answer is suggested.

| Question | Choices | What the choices mean |
| --- | --- | --- |
| Did you agree? | Yes, conditional, no, unclear | Yes commits to doing it. Conditional depends on something or is a maybe. No turns it down. Unclear doesn't settle it, as in a dodge |
| How much did you mean to show you wanted to do it? | Wanted to, no feeling either way, would rather not, unclear | Whatever the answer, how much the owner meant to show they wanted to do it. After a no, wanted to means they'd have liked to |
| How annoyed did you mean to sound? | Not at all, a little, clearly | Annoyance at the person or the request, as the owner meant it to come across |
| Would you really send this? | Yes, close, no | Close means something like it with small changes. No flags a reply the owner would never send, such as a stance they'd never take with this person |
| Was the situation realistic? | 1 to 5 | Whether people in the roles the setting gives would text like this. 1 is never, 5 is an everyday exchange for them. It rates the situation, not the reply |

The first three follow the reader questions in the [annotation guide](annotation-guide.md) with two changes. Willingness adds a middle answer for a reply that shows no feeling either way, and annoyance has two strengths where readers answer only whether they see signs of it. To compare with readers, agreement carries over as it is. Willingness keeps `comfortable` and `reluctant`, and `neutral` folds into the readers' `unclear`, as the guide labels "can't, i'm working". Annoyance `none` becomes `no_sign`, and `a_little` and `clearly` become `signs`.

## How the game picks the next item

- Every block of 8 replies uses each stance once, in an order shuffled for each block.
- Every situation gets one reply before any gets a second. With 120 situations the first pairs start at reply 121, so the 40-reply pilot has none.
- Among situations with equally few replies, the stance goes to the context it has had least, welcome, burden or neutral. With no skips, by reply 240 each stance has 10 situations of each context.
- When a situation comes back, it goes where possible to a stance one label apart from its first, the kind of pair made least so far first. With no skips, 96 of the first 120 pairs are one label apart, including 10 happy and reluctant yes pairs, 8 reluctant and irritated yes pairs and 12 soft and direct no pairs.
- A skip doesn't use up its stance. The stance goes to the next situation. A skip because the stance doesn't fit drops only that situation in that stance, and any other skip drops the situation.
- The server works out the next item from the saved file alone, so closing the page or restarting the game continues where it stopped. Each situation can take at most 8 replies, one per stance.

## The situations

The situations are invented. An AI assistant, Claude Opus 5.5, wrote them into `writer_scenarios.json` at the repository root, and each one records that in its `provenance` field, which the game shows under the messages. Each situation holds an `id`, the `relationship`, the `asker`'s name, a `setting` line, up to two earlier messages in `history`, each from the `writer` or the `asker`, the `request` and the `provenance`. Its `context` field labels the earlier messages as making the request welcome, a burden or neutral. The game never shows that label, so it can't steer the reply, and it stays for later analysis.

- **American setting.** Every situation is set in American everyday life, with apartments, trash night and a soccer team, so the owner isn't switching between two countries.
- **Plain circumstances.** An earlier message from the owner states a fact, such as "off work friday" or "heading down for coffee". It never offers help or wishes for the thing about to be asked, since a refusal to one's own offer would be a performance.
- **Varied burdens.** A request is a burden for different reasons, such as a busy week, a turn already done, a clash with another plan, a bad past experience with this person, money, or distance and space.
- **Roles.** The owner plays many roles across the bank, from student to team lead to part-time shop worker, which is why the realism question asks about people in the role rather than the owner's own life.

None of the text copies Circa, CEI or CSC. Every request, setting and earlier message line was searched in those files, and none shares a run of six words with them. Only everyday replies of one or two words, such as "yeah" and "saw it", appear in them whole.

## What is stored, and where

Replies go to `../../work/human/writer.jsonl`, counted from the repository root, which is outside the repository and outside git.

- The game creates that folder readable only by the owner's account, and the file the same way.
- It refuses to start if the data file would sit inside this repository or any other git checkout.
- It serves only on 127.0.0.1 and turns away requests that come from other websites. At startup it makes a random key and prints it at the end of the address, after the `#`, which a browser never sends to the server. The page sends the key with every request, and the game refuses any request without it, so another program or another account on this Mac can't read, add or undo replies while the game runs.
- The page loads nothing from the internet. Nothing is sent anywhere, and no model sees a reply until a separate decision says so.
- Each save adds one line. A line the game can't read stops it with that line's number, so nothing is dropped without notice.
- Undo removes the last line, but only when the game would offer that same situation and stance again. After situations are added to the bank it refuses and nothing changes. Before removing the line it adds a copy, with the time it was undone, to `writer-undone.jsonl` in the same private folder, so an undone reply is never lost.

| Field | What it holds |
| --- | --- |
| `kind` | `reply` or `skip` |
| `id` | A random id for the record, which Undo checks so it removes the line the page meant |
| `scenario_id` | The situation answered |
| `scenario_sha256` | A fingerprint of the situation's exact text, so a reply stays tied to the version it answered if the bank is edited later |
| `stance` | The key of the stance assigned, such as `reluctant_yes` |
| `reply` | The reply as typed, without leading or trailing spaces |
| `agreement` | `yes`, `conditional`, `no` or `unclear` |
| `willingness` | `comfortable`, `neutral`, `reluctant` or `unclear` |
| `annoyance` | `none`, `a_little` or `clearly` |
| `would_send` | `yes`, `close` or `no` |
| `realistic` | 1 to 5 |
| `shown_at` | When the situation appeared, in UTC |
| `first_key_at` | The first keystroke of the reply, in UTC |
| `sent_at` | When the reply was sent, in UTC |
| `saved_at` | When the game saved the record, in UTC |
| `typing_seconds` | Seconds spent typing, from a keystroke to Send, leaving out pauses and time on another tab |
| `app_version` | The game version, `writer-game-2` |

A skip holds `kind`, `id`, `scenario_id`, `scenario_sha256`, `stance`, `reason`, `note`, `shown_at`, `saved_at` and `app_version`. The reason is `stance_misfit` when the stance doesn't fit the situation, otherwise `implausible`, `unclear`, `personal` or `other`, and the note is optional free text.

## The planned model test

It isn't built yet. These rules are fixed here before the pilot's first reply, and they go into the [follow-up protocol](followup-protocol.md) unchanged before any model run.

- A model sees what the game showed the owner apart from the stance, which is the setting line, the relationship, the earlier messages and the request, plus the owner's reply. It is told the writer was asked to answer in one of the eight stances above, each used equally often, and is shown their names and card wording, without being told which one applied. It never sees the assigned stance, the self-labels or the context label.
- For each of the three questions it gives a probability for every choice. A Brier score compares that with the owner's label, the same score the public tests use against reader votes, where 0 is perfect and 2 is as wrong as possible.
- The main score leaves out replies the owner marked "would you really send this" no, and reports them on their own.
- Because one situation gets replies in two stances, a pair score asks whether a model's forecast moves between the two replies the way the owner's labels moved. Pairs start at reply 121, and pairs one label apart are reported on their own, since a model can follow a pair that differs in every label without reading closely.
- A separate count shows how often each self-label is among the answers that fit the assigned stance, from the table above. A low match would mean the stance cards need rewording.

Scores are read beside yardsticks computed on the same replies, as the [methods audit](methods-audit.md) requires.

1. **Even split.** Equal shares for every choice.
2. **Usual mix.** The owner's own label shares across all other situations, leaving out every reply to the situation being scored.
3. **Hedge-word rule.** A reply containing any of these phrases counts as hedged, matched as whole words and ignoring case and punctuation. The phrases are i guess, i suppose, i mean, i think, if i have to, if i must, i can try, i'll try, maybe, might, we'll see, not sure, kind of, kinda, sort of, probably, fine, whatever, ugh, hmm and eh. A hedged reply gets the label shares of the owner's hedged replies to other situations, and an unhedged reply gets those of the unhedged ones. The list is fixed now and doesn't change after replies are read.
4. **Word counter.** A word counter that learns which words go with which label from the owner's other replies, with the scored situation left out, then reads only the reply.

## Precedent

- [iSarcasm](https://aclanthology.org/2020.acl-main.118/) (Oprea and Magdy, ACL 2020) had people label tweets they had written themselves as sarcastic or not, so the label is the writer's intent. [iSarcasmEval](https://aclanthology.org/2022.semeval-1.111/) carried the same idea into a shared task.
- The [Conversational Sarcasm Corpus](https://github.com/CoPsyN/CSC) had writers reply to described situations in an assigned role, a best friend or a colleague, and rate their own replies for sarcasm, while four observers rated the same replies. The [project's CSC notes](public-csc.md) show that on 15 to 19% of replies most observers landed on the other side of the sarcasm line from the writer, which is why writer labels and reader votes are kept apart here.
- [Circa](https://aclanthology.org/2020.emnlp-main.601) had people write replies for imagined everyday situations, so elicited writing in a described scene has precedent too.
- Assigning the target and keeping the writer's own report has direct precedent. [deISEAR](https://aclanthology.org/P19-1391/) (Troiano, Padó and Klinger, ACL 2019) had people write event descriptions for a given emotion, then had five readers judge the emotion. [crowd-enVENT](https://aclanthology.org/2023.cl-1.1/) (Troiano, Oberländer and Klinger, Computational Linguistics 2023) had people describe events for particular emotions and report their own appraisals, then had readers reconstruct both. CSC assigned the relationship, not the intent. Here the stance is assigned and the self-labels record what came out, which is why the labels, not the stance, are the answer key.

## Limits

- **One writer.** Every reply is in the owner's style. A score says how well a model reads this person, not people in general.
- **Performed, not spontaneous.** The owner is told the stance, so replies may be more marked than ones sent in real life. The "would you really send this" answer flags the ones the owner wouldn't send, and those stay out of the main score.
- **Model-written situations.** An AI assistant wrote the situations, so they may be tidier and more alike than real life, and models may find text around them easier to read. The realism rating and the skips track how far they ring true.
- **Words put in the owner's mouth.** The earlier messages marked "You" were written by the same AI assistant, so the owner answers after lines they didn't choose. They state only circumstances, and the stance-doesn't-fit skip covers a pairing that still clashes.
- **The writer knows the study.** The owner knows hedges like "i guess" are of interest, which may push replies toward textbook cues. The hedge-word rule shows whether such cues alone carry the score.
- **Labels may lean toward the stance.** The stance card is hidden while the owner labels, but the owner still remembers the stance just given, so labels may agree with it more than the reply alone would justify. They say nothing about how other people would hear the reply, which the [reader study](new-set-sources.md) covers.
- **Small and clustered numbers.** Even at 240 replies, one stance's share is known only to within roughly 18 points either way, and the two replies to each situation make the real ranges wider still.
- **Private.** The replies are the owner's own words and stay out of git. Sharing or publishing any of them would need its own decision.

## Run it

From the repository root.

```sh
python3.12 writer_game.py
```

It serves the game on port 8770, prints the address to open with its key, and prints where replies are saved. `--scenarios` points at another situation bank, `--data` at another private file outside git, and `--port` changes the port. The checks run without the real replies.

```sh
python3.12 -B -m unittest test_writer_game
```
