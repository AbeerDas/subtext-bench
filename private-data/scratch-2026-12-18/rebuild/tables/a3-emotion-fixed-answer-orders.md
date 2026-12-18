# A3. Emotion, fixed answer orders

Emotion, fixed answer orders. 300 reused rows from the pilot's item set, full view. Every row here is exploratory, since these items were seen before the freeze (protocol section 20). Lower loss is better. The primary yardstick is type_mix, and the minus column is a point difference from it on the same rows. A saved comparison is the run file's own paired bootstrap. A row rescored from answers an earlier file saved appears once, under that file. Rank sets need per-row scores and stay PENDING until the version 3 analysis runs, which lists them in its own table. PENDING rows are planned models with no saved row in this order and carry no value.

| Row | Kind | Order | Settings class | Source | Rows | Unusable | Loss | Minus primary yardstick | Saved comparison [95%] | Rank set |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Even split | Yardstick |  |  | results/references.json | 300 |  | .875 |  |  |  |
| Usual mix | Yardstick |  |  | results/references.json | 300 |  | .854 |  |  |  |
| Usual mix in the same type | Primary yardstick |  |  | results/references.json | 300 |  | .834 |  |  |  |
| Usual mix of the other four types | Yardstick |  |  | results/references.json | 300 |  | .867 |  |  |  |
| Always the commonest emotion | Yardstick |  |  | results/references.json | 300 |  | 1.600 |  |  |  |
| Always the type's commonest emotion | Yardstick |  |  | results/references.json | 300 |  | 1.456 |  |  |  |
| Readers predicting each other | Yardstick |  |  | results/references.json | 300 |  | .810 |  |  |  |
| Noise floor | Reference no model can reach |  |  | docs/methods-audit.md, M10 |  |  | .676 |  |  |  |
| GPT-4.1 mini | Model | fixed | A | results/pilot.json | 300 | 0 | .997 | +.163 |  | PENDING |
| Claude Haiku 4.5 | Model | fixed | A | results/pilot.json | 300 | 5 | .920 | +.086 |  | PENDING |
| DeepSeek V4.1 Flash | Model | fixed | A | results/pilot.json | 300 | 1 | .946 | +.112 |  | PENDING |
| Gemma 4 31B | Model | fixed | A | results/pilot.json | 300 | 0 | 1.016 | +.181 |  | PENDING |
| GPT-4o mini | Model | fixed | A | results/runs/2026-12-18-older-cei.json | 300 | 0 | .892 | +.057 |  | PENDING |
| GPT-4o | Model | fixed | A | results/runs/2026-12-18-older-cei.json | 300 | 0 | .894 | +.060 |  | PENDING |
| Claude Opus 4.5 | Model | fixed | A | results/runs/2026-12-18-older-cei.json | 300 | 6 | 1.024 | +.190 |  | PENDING |
| GPT-6.3 Astra | Model | fixed | B | results/runs/2026-12-17-strong-emotion.json | 300 | 0 | 1.010 | +.176 |  | PENDING |
| Claude Opus 5.5 | Model | fixed | B | results/runs/2026-12-17-strong-emotion.json | 300 | 4 | .937 | +.103 |  | PENDING |
