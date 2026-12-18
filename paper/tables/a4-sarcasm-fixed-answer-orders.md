# A4. Sarcasm, fixed answer orders

Sarcasm, fixed answer orders. 256 reused rows from the pilot's item set, full view. Every row here is exploratory, since these items were seen before the freeze (protocol section 20). Lower loss is better. The primary yardstick is situation_rate, and the minus column is a point difference from it on the same rows. A saved comparison is the run file's own paired bootstrap. A row rescored from answers an earlier file saved appears once, under that file. Rank sets need per-row scores and stay PENDING until the version 3 analysis runs, which lists them in its own table. PENDING rows are planned models with no saved row in this order and carry no value.

| Row | Kind | Order | Settings class | Source | Rows | Unusable | Loss | Minus primary yardstick | Saved comparison [95%] | Rank set |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Even split | Yardstick |  |  | results/references.json | 256 |  | .500 |  |  |  |
| Usual mix | Yardstick |  |  | results/references.json | 256 |  | .483 |  |  |  |
| Usual rate in the same situation | Yardstick |  |  | results/references.json | 256 |  | .462 |  |  |  |
| Situation rate pulled toward the usual mix | Primary yardstick |  |  | results/references.json | 256 |  | .448 |  |  |  |
| Readers predicting each other | Reference no model can reach |  |  | docs/methods-audit.md, M10 |  |  | .460 |  |  |  |
| Noise floor | Reference no model can reach |  |  | docs/methods-audit.md, M10 |  |  | .345 |  |  |  |
| GPT-4.1 mini | Model | fixed | A | results/pilot.json | 256 | 0 | .572 | +.123 |  | PENDING |
| Claude Haiku 4.5 | Model | fixed | A | results/pilot.json | 256 | 0 | .512 | +.063 |  | PENDING |
| DeepSeek V4.1 Flash | Model | fixed | A | results/pilot.json | 256 | 0 | .442 | −.007 |  | PENDING |
| Gemma 4 31B | Model | fixed | A | results/pilot.json | 256 | 0 | .471 | +.023 |  | PENDING |
| GPT-4o mini | Model | fixed | A | results/runs/2026-12-18-older-csc.json | 256 | 0 | .463 | +.014 |  | PENDING |
| GPT-4o | Model | fixed | A | results/runs/2026-12-18-older-csc.json | 256 | 0 | .588 | +.140 |  | PENDING |
| Claude Opus 4.5 | Model | fixed | A | results/runs/2026-12-18-older-csc.json | 256 | 0 | .429 | −.020 |  | PENDING |
