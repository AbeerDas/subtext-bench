# T3b. Flipped meaning, shuffled answer orders

Flipped meaning, shuffled answer orders. 200 reused rows from the pilot's item set, full view. Every row here is exploratory, since these items were seen before the freeze (protocol section 20). Lower loss is better. The primary yardstick is word_counter_question_reply, and the minus column is a point difference from it on the same rows. A saved comparison is the run file's own paired bootstrap. Rank sets need per-row scores and stay PENDING until the version 3 analysis runs. PENDING rows are planned models with no saved row in this order and carry no value.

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
| Claude Haiku 4.5 | Model | shuffled | A | results/runs/2026-12-18-frontier-contrast.json | 200 | 2 | .702 | +.139 | word_counter_reply, +.156 [.055, .257]; half_yes_no, +.143 [.068, .222]; usual_mix, +.142 [.070, .218] | PENDING | 7 of 45 | 27 of 49 |
| GPT-6.3 Astra | Model | shuffled | B | results/runs/2026-12-18-frontier-contrast.json | 200 | 0 | .156 | −.407 | word_counter_reply, −.390 [−.454, −.332]; half_yes_no, −.403 [−.430, −.373]; usual_mix, −.404 [−.433, −.373] | PENDING | 43 of 46 | 47 of 49 |
| Claude Opus 5.5 | Model | shuffled | B | results/runs/2026-12-18-frontier-contrast.json | 200 | 3 | .209 | −.354 | word_counter_reply, −.337 [−.409, −.271]; half_yes_no, −.350 [−.390, −.304]; usual_mix, −.351 [−.391, −.305] | PENDING | 41 of 45 | 45 of 47 |
| Gemini 4 Carbon | Model | shuffled | B | results/runs/2026-12-18-frontier-contrast.json | 200 | 0 | .168 | −.395 | word_counter_reply, −.378 [−.443, −.317]; half_yes_no, −.391 [−.421, −.359]; usual_mix, −.392 [−.423, −.360] | PENDING | 40 of 46 | 45 of 49 |
| Claude Fable 5.2 | Model | shuffled | B | results/runs/2026-12-18-frontier-contrast.json | 200 | 1 | .166 | −.396 | word_counter_reply, −.380 [−.446, −.318]; half_yes_no, −.392 [−.419, −.360]; usual_mix, −.394 [−.422, −.360] | PENDING | 43 of 46 | 47 of 48 |
| GPT-4.1 mini | Model, stub | shuffled | A | waits on the shuffled reruns of 18 December | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| DeepSeek V4.1 Flash | Model, stub | shuffled | A | waits on the shuffled reruns of 18 December | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Gemma 4 31B | Model, stub | shuffled | A | waits on the shuffled reruns of 18 December | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| GPT-4o mini | Model, stub | shuffled | A | waits on the shuffled reruns of 18 December | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| GPT-4o | Model, stub | shuffled | A | waits on the shuffled reruns of 18 December | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Claude Opus 4.5 | Model, stub | shuffled | A | waits on the shuffled reruns of 18 December | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| GPT-6.2 Sol | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| GPT-6 Luna | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Claude Sonnet 5.5 | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Claude Haiku 5.5 | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Gemini 4 Hydrogen | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Kimi K3.1 Pro | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Qwen3.6 35B | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| GLM-5.4 | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| GLM-5.3 Flash | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Mistral Large 4 | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
| Muse Spark open | Model, stub | shuffled | B | waits on T-039 | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |
