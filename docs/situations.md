# Which conversations are worth testing?

The examples here are invented to explain contrasts. They are neither observations nor labeled test items. The first public runs do not use them.

## Keep the message fixed

| Prior exchange | Final line | What remains uncertain |
| --- | --- | --- |
| Earlier Sam offered to pick up the cake on the way home. Jo asks if Sam can still go. | oh i can do it i guess | A habit of hedging might coexist with a sincere offer. |
| Sam already did the last two pickups and hoped for an early night. Jo asks the same question. | oh i can do it i guess | Sam may agree while wanting an easy way out. Irritation needs separate evidence. |
| Sam has just checked whether the bakery closes before the bus arrives. | oh i can do it i guess | The uncertainty could concern feasibility. |
| No earlier messages are shown. Only Jo's request appears. | oh i can do it i guess | More than one reading is plausible. Preserve the split. |
| Both dinner options were welcome. Someone asks for a final choice. | oh whatever yeah | Indifference to the options could be comfortable. |
| A request for somewhere quieter was ignored twice. The same choice is pushed again. | oh whatever yeah | Agreement can coexist with resignation. Ask what evidence justifies any claim of anger. |

An informative response might be “i can grab it if you’re trying to get home early, just let me know.” With a cheerful prior offer, “thanks! i’ll send the address” might fit better. A check-in can itself feel patronizing if overused. Compare plausible replies blindly.

## The broader situation menu

Pick cases by the social action first. Vary the relationship and setting separately. Start with ordinary low-stakes requests, include a willing control for every difficult example and add complexity only if it changes what can be learned.

| Social action | Short fictional cue | Contrast to preserve |
| --- | --- | --- |
| Accepting a favor request | i can do it i guess | Willing offer vs reluctant commitment vs uncertainty about timing |
| Yielding a choice | whatever yeah | No preference vs giving up after being ignored |
| Soft refusal | i have an early morning | Decline vs scheduling constraint with a possible alternative |
| Conditional yes | if i'm back by six | Real condition vs polite avoidance |
| Indirect request | are you near the store | Checking location vs asking for a pickup |
| Reassurance | no worries | Genuine forgiveness vs ending an awkward topic |
| Terse acknowledgment | k | Usual brevity vs a response after a disagreement |
| Teasing | nice one | Affectionate joke vs public embarrassment |
| Praise after a failure | great timing | Sincere relief vs sarcasm |
| Credit and status | glad we all got to help | Recognition vs exclusion from credit, including a lab or student group |
| Repair after friction | sorry you took it that way | Attempted repair vs shifting responsibility |
| Pressure through politeness | only if you have time | Real ability to decline vs a request from someone controlling the schedule |

The twelve possible **settings and requests** in the original design were cake, venue and ride among friends, bins, lending and overnight guests at home, a call, visit and groceries with family, and shift cover, slides and organizing a meetup in groups. These are a menu. Twelve hand-written examples cannot estimate all twelve effects. One ordinary request can appear in many kinds of relationships.

## Avoid the scripted feel

1. Start with counts in existing human corpora. Separate naturally occurring messages, prompted human responses, script dialogue, controlled edits and synthetic examples in every record. [Source guide](corpus-sources.md)
2. Inspect answer length, fragments, spelling, emoji, corrections, turn boundaries and ordinary positive cases. Check these by conversation. Do not standardize away the signal, or add random slang and typos as a substitute for naturalness.
3. Keep topic, relationship history, authority direction, cost of refusal and public versus private visibility in separate fields. A colleague can also be a friend. Missing context remains unknown. [Coding plan](relationships.md)
4. For future experiments, compare identical wording across different histories, plain wording at fixed history, and a history that changes an irrelevant fact. Check that edited versions remain believable and keep every version in one split. Never convert “I meant it” into a reader vote.
5. Record AI use at each step. It can propose contrasts, identify suspicious imbalances and help write tests. Independent evidence must support the target. A model writing the exchange, inventing its correct reading and grading itself would measure agreement with that authoring process.

### Adjacent evidence from the original brief

[Text pauses](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2025.1410698/full) and [spoken whatever](https://www.isca-archive.org/interspeech_2007/benus07_interspeech.pdf) motivate separate controls for typography and absent vocal information. [SwDA-IA](https://aclanthology.org/2022.naacl-main.345/) motivates showing only preceding turns. [SOTOPIA](https://arxiv.org/abs/2310.11667) and [AttuneBench](https://arxiv.org/abs/2605.21739) motivate a future dynamic study. See [the behavioral review](evidence-interaction.md) before adding simulated partners.
