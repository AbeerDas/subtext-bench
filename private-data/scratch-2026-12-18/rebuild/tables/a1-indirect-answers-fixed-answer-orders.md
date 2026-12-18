# A1. Indirect answers, fixed answer orders

Indirect answers, fixed answer orders. 200 reused rows from the pilot's item set, full view. Every row here is exploratory, since these items were seen before the freeze (protocol section 20). Lower loss is better. The primary yardstick is word_counter_reply_blocked, and the minus column is a point difference from it on the same rows. A saved comparison is the run file's own paired bootstrap. A row rescored from answers an earlier file saved appears once, under that file. Rank sets need per-row scores and stay PENDING until the version 3 analysis runs, which lists them in its own table. PENDING rows are planned models with no saved row in this order and carry no value.

| Row | Kind | Order | Settings class | Source | Rows | Unusable | Loss | Minus primary yardstick | Saved comparison [95%] | Rank set |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Even split | Yardstick |  |  | results/references.json | 200 |  | .875 |  |  |  |
| Usual mix | Yardstick |  |  | results/references.json | 200 |  | .713 |  |  |  |
| Usual mix in the same setting | Yardstick |  |  | results/references.json | 200 |  | .683 |  |  |  |
| Word counter, reply only | Yardstick |  |  | results/references.json | 200 |  | .441 |  |  |  |
| Word counter, question and reply | Yardstick |  |  | results/references.json | 200 |  | .499 |  |  |  |
| Word counter, reply only, repeat replies removed | Primary yardstick |  |  | results/references.json | 200 |  | .457 |  |  |  |
| Word counter, question and reply, repeat replies removed | Yardstick |  |  | results/references.json | 200 |  | .517 |  |  |  |
| Readers predicting each other | Reference no model can reach |  |  | docs/methods-audit.md, M10 |  |  | .309 |  |  |  |
| Noise floor | Reference no model can reach |  |  | docs/methods-audit.md, M10 |  |  | .248 |  |  |  |
| GPT-4.1 mini | Model | fixed | A | results/pilot.json | 200 | 0 | .591 | +.134 |  | PENDING |
| Claude Haiku 4.5 | Model | fixed | A | results/pilot.json | 200 | 0 | .516 | +.060 |  | PENDING |
| DeepSeek V4.1 Flash | Model | fixed | A | results/pilot.json | 200 | 0 | .534 | +.077 |  | PENDING |
| Gemma 4 31B | Model | fixed | A | results/pilot.json | 200 | 0 | .464 | +.008 |  | PENDING |
| GPT-4o mini | Model | fixed | A | results/runs/2026-12-18-older-pairs.json | 200 | 0 | .572 | +.115 |  | PENDING |
| GPT-4o | Model | fixed | A | results/runs/2026-12-18-older-pairs.json | 200 | 0 | .491 | +.034 |  | PENDING |
| Claude Opus 4.5 | Model | fixed | A | results/runs/2026-12-18-older-pairs.json | 200 | 0 | .429 | −.028 |  | PENDING |
