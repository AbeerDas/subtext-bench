# T3a. Indirect answers, shuffled answer orders

Indirect answers, shuffled answer orders. 200 reused rows from the pilot's item set, full view. Every row here is exploratory, since these items were seen before the freeze (protocol section 20). Lower loss is better. The primary yardstick is word_counter_reply_blocked, and the minus column is a point difference from it on the same rows. A saved comparison is the run file's own paired bootstrap. Rank sets need per-row scores and stay PENDING until the version 3 analysis runs. PENDING rows are planned models with no saved row in this order and carry no value.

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
| Claude Haiku 4.5 | Model | shuffled | A | results/runs/2026-12-18-frontier-pairs.json | 200 | 0 | .671 | +.214 | word_counter_reply, +.230 [.158, .301]; setting_mix, −.012 [−.106, .078]; usual_mix, −.042 [−.109, .024] | PENDING |
| GPT-6.3 Astra | Model | shuffled | B | results/runs/2026-12-18-frontier-pairs.json | 200 | 0 | .281 | −.176 | word_counter_reply, −.161 [−.206, −.117]; setting_mix, −.402 [−.472, −.336]; usual_mix, −.432 [−.476, −.389] | PENDING |
| Claude Opus 5.5 | Model | shuffled | B | results/runs/2026-12-18-frontier-pairs.json | 200 | 4 | .334 | −.123 | word_counter_reply, −.107 [−.160, −.053]; setting_mix, −.349 [−.417, −.284]; usual_mix, −.378 [−.427, −.329] | PENDING |
| Gemini 4 Carbon | Model | shuffled | B | results/runs/2026-12-18-frontier-pairs.json | 200 | 0 | .283 | −.174 | word_counter_reply, −.158 [−.206, −.112]; setting_mix, −.400 [−.468, −.336]; usual_mix, −.430 [−.471, −.389] | PENDING |
| Claude Fable 5.2 | Model | shuffled | B | results/runs/2026-12-18-frontier-pairs.json | 200 | 1 | .293 | −.163 | word_counter_reply, −.148 [−.195, −.103]; setting_mix, −.389 [−.456, −.325]; usual_mix, −.419 [−.460, −.376] | PENDING |
| GPT-4.1 mini | Model, stub | shuffled | A | waits on the shuffled reruns of 18 December | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| DeepSeek V4.1 Flash | Model, stub | shuffled | A | waits on the shuffled reruns of 18 December | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Gemma 4 31B | Model, stub | shuffled | A | waits on the shuffled reruns of 18 December | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| GPT-4o mini | Model, stub | shuffled | A | waits on the shuffled reruns of 18 December | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| GPT-4o | Model, stub | shuffled | A | waits on the shuffled reruns of 18 December | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Claude Opus 4.5 | Model, stub | shuffled | A | waits on the shuffled reruns of 18 December | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| GPT-6.2 Sol | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| GPT-6 Luna | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Claude Sonnet 5.5 | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Claude Haiku 5.5 | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Gemini 4 Hydrogen | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Kimi K3.1 Pro | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Qwen3.6 35B | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| GLM-5.4 | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| GLM-5.3 Flash | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Mistral Large 4 | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Muse Spark open | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
