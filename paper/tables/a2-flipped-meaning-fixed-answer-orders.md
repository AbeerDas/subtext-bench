# A2. Flipped meaning, fixed answer orders

Flipped meaning, fixed answer orders. 200 reused rows from the pilot's item set, full view. Every row here is exploratory, since these items were seen before the freeze (protocol section 20). Lower loss is better. The primary yardstick is word_counter_question_reply, and the minus column is a point difference from it on the same rows. A saved comparison is the run file's own paired bootstrap. A row rescored from answers an earlier file saved appears once, under that file. Rank sets need per-row scores and stay PENDING until the version 3 analysis runs, which lists them in its own table. PENDING rows are planned models with no saved row in this order and carry no value.

| Row | Kind | Order | Settings class | Source | Rows | Unusable | Loss | Minus primary yardstick | Saved comparison [95%] | Rank set | Flips both right | Stable both right |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Even split | Yardstick |  |  | results/references.json | 200 |  | .875 |  |  |  | 0 of 46 | 0 of 49 |
| Usual mix | Yardstick |  |  | results/references.json | 200 |  | .560 |  |  |  | 0 of 46 | 27 of 49 |
| Usual mix in the same setting | Yardstick |  |  | results/references.json | 200 |  | .553 |  |  |  | 0 of 46 | 32 of 49 |
| Half yes, half no | Yardstick |  |  | results/references.json | 200 |  | .558 |  |  |  | 0 of 46 | 0 of 49 |
| Word counter, reply only | Yardstick |  |  | results/references.json | 200 |  | .546 |  |  |  | 0 of 46 | 41 of 49 |
| Word counter, question and reply | Primary yardstick |  |  | results/references.json | 200 |  | .563 |  |  |  | 9 of 46 | 37 of 49 |
| Word counter, reply only, repeat replies removed | Yardstick |  |  | results/references.json | 200 |  | .551 |  |  |  | 0 of 46 | 40 of 49 |
| Word counter, question and reply, repeat replies removed | Yardstick |  |  | results/references.json | 200 |  | .569 |  |  |  | 9 of 46 | 35 of 49 |
| Readers predicting each other | Reference no model can reach |  |  | docs/methods-audit.md, M10 |  |  | .200 |  |  |  |  |  |
| Noise floor | Reference no model can reach |  |  | docs/methods-audit.md, M10 |  |  | .133 |  |  |  |  |  |
| GPT-4.1 mini | Model | fixed | A | results/pilot.json | 200 | 0 | .635 | +.072 |  | PENDING | 14 of 46 | 27 of 49 |
| Claude Haiku 4.5 | Model | fixed | A | results/pilot.json | 200 | 0 | .444 | −.118 |  | PENDING | 15 of 46 | 40 of 49 |
| DeepSeek V4.1 Flash | Model | fixed | A | results/pilot.json | 200 | 0 | .542 | −.021 |  | PENDING | 13 of 46 | 34 of 49 |
| Gemma 4 31B | Model | fixed | A | results/pilot.json | 200 | 1 | .545 | −.018 |  | PENDING | 19 of 45 | 34 of 49 |
| GPT-4o mini | Model | fixed | A | results/runs/2026-12-18-older-contrast.json | 200 | 0 | .589 | +.026 |  | PENDING | 14 of 46 | 34 of 49 |
| GPT-4o | Model | fixed | A | results/runs/2026-12-18-older-contrast.json | 200 | 0 | .511 | −.052 |  | PENDING | 19 of 46 | 30 of 49 |
| Claude Opus 4.5 | Model | fixed | A | results/runs/2026-12-18-older-contrast.json | 200 | 0 | .299 | −.264 |  | PENDING | 32 of 46 | 42 of 49 |
