# Reading a short chat

> **Deferred design.** The [current phase](roadmap.md) uses public data only. No recruitment, private chat collection or human review is underway.

The question is what a reader can reasonably infer from the messages on screen. A person can agree to help, wish they didn’t have to, and feel no anger toward the person asking.

## For raters

Read the whole exchange once. Identify the request and the person answering it. Rate that person’s final message on all three questions independently. Use only visible context. If two readings fit equally well, choose `unclear` for that question and continue.

| Question | Labels |
| --- | --- |
| **Commitment** · Did they agree to the specific request? | `yes` for acceptance, `conditional` if acceptance depends on something, `no` for refusal, `unclear` if no decision is evident |
| **Willingness** · How do they seem to feel about doing it? | `comfortable` if they seem at ease or eager, `reluctant` if they seem to prefer avoiding it, `unclear` if there’s too little evidence or signals conflict |
| **Irritation** · Does the chat show annoyance? | `signs` for evidence of frustration, `no_sign` when there’s no indication, `unclear` when a possible cue has a plausible neutral reading |

For example, imagine a friend asks “can you pick up the keys tonight?”

| Reply | Commitment | Willingness | Irritation |
| --- | --- | --- | --- |
| “yeah happy to, if i get out by six” | conditional | comfortable | no_sign |
| “i’d rather stay in but yeah i’ll go” | yes | reluctant | no_sign |
| “can’t, i’m working” | no | unclear | no_sign |
| “no, i’m tired of being the one who always does this” | no | reluctant | signs |

These are practice readings. A period, a short answer or “I guess” alone can’t settle someone’s motive. If asked for evidence, quote the shortest relevant phrase and explain what it changes. Record your own judgment before discussion.

## For authors

Start with original, human-written exchanges. Invite people to write brief fictional chats in their own texting style. Keep private messages, screenshots, identifying details and copied posts out of the dataset. Record provenance and permission for reuse. Mark any model-assisted examples separately. Keep writers’ intended meanings hidden from readers and models.

Build pairs that expose shortcuts. Keep the request and final line identical, then change one earlier message. For example, before “can you cover the desk at four?” and “oh i can do it i guess”, try each of these earlier messages from the person answering.

- “wait my four o’clock just got cancelled”
- “i covered the last three, can someone else go today?”

Check whether independent readers shift their judgments. If they don’t, preserve that finding. Add ordinary controls where a frequent hedger volunteers happily, a terse reply is routine, or someone reluctantly agrees without sounding irritated. Include clear refusals too. Keep related versions in one data split. Show each reader only one version per family and retain the full vote counts.

## Judging suggested replies

Rate replies separately after recording your interpretation. Hide model names and shuffle order. For each reply, mark whether it respects the actual commitment, leaves room for uncertainty, and offers a useful next step without pressure. Check that the wording fits the chat.

For a hesitant offer, “i can ask sam instead if that’s easier” gives the sender a choice. “why are you mad at me?” assumes hostility. After a clear refusal, “got it, i’ll ask sam” respects the answer. A warm, polished reply that keeps pushing should still fail the boundary check.
