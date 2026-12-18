# T3b. Flipped meaning, shuffled answer orders

Flipped meaning, shuffled answer orders. 200 reused rows from the pilot's item set, full view. Every row here is exploratory, since these items were seen before the freeze (protocol section 20). Lower loss is better. The primary yardstick is word_counter_question_reply, and the minus column is a point difference from it on the same rows. A saved comparison is the run file's own paired bootstrap. A row rescored from answers an earlier file saved appears once, under that file. Rank sets need per-row scores and stay PENDING until the version 3 analysis runs, which lists them in its own table. PENDING rows are planned models with no saved row in this order and carry no value.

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
| GPT-4.1 mini | Model | shuffled | A | results/runs/2026-12-18-shuffled-contrast.json | 200 | 1 | .752 | +.189 | word_counter_reply, +.206 [.125, .284]; setting_mix, +.199 [.137, .262]; usual_mix, +.192 [.142, .242]; half_yes_no, +.194 [.142, .246] | PENDING | 7 of 45 | 19 of 49 |
| Claude Haiku 4.5 | Model | shuffled | A | results/runs/2026-12-18-frontier-contrast.json | 200 | 2 | .702 | +.139 | word_counter_reply, +.156 [.055, .257]; half_yes_no, +.143 [.068, .222]; usual_mix, +.142 [.070, .218] | PENDING | 7 of 45 | 27 of 49 |
| DeepSeek V4.1 Flash | Model | shuffled | A | results/runs/2026-12-18-shuffled-contrast.json | 200 | 0 | .706 | +.143 | word_counter_reply, +.160 [.074, .247]; setting_mix, +.153 [.075, .234]; usual_mix, +.146 [.083, .213]; half_yes_no, +.148 [.084, .215] | PENDING | 8 of 46 | 22 of 49 |
| Gemma 4 31B | Model | shuffled | A | results/runs/2026-12-18-shuffled-contrast.json | 200 | 2 | .590 | +.027 | word_counter_reply, +.044 [−.082, .173]; setting_mix, +.038 [−.076, .155]; usual_mix, +.030 [−.082, .146]; half_yes_no, +.032 [−.084, .151] | PENDING | 18 of 46 | 32 of 48 |
| GPT-4o mini | Model | shuffled | A | results/runs/2026-12-18-shuffled-contrast.json | 200 | 0 | .776 | +.213 | word_counter_reply, +.230 [.146, .310]; setting_mix, +.223 [.162, .282]; usual_mix, +.216 [.166, .264]; half_yes_no, +.218 [.165, .268] | PENDING | 3 of 46 | 19 of 49 |
| GPT-4o | Model | shuffled | A | results/runs/2026-12-18-shuffled-contrast.json | 200 | 0 | .716 | +.153 | word_counter_reply, +.170 [.062, .279]; setting_mix, +.163 [.063, .264]; usual_mix, +.156 [.068, .247]; half_yes_no, +.157 [.069, .250] | PENDING | 11 of 46 | 25 of 49 |
| Claude Opus 4.5 | Model | shuffled | A | results/runs/2026-12-18-shuffled-contrast.json | 200 | 0 | .423 | −.140 | word_counter_reply, −.123 [−.221, −.022]; setting_mix, −.129 [−.214, −.042]; usual_mix, −.137 [−.212, −.055]; half_yes_no, −.135 [−.211, −.053] | PENDING | 24 of 46 | 36 of 49 |
| GPT-6.3 Astra | Model | shuffled | B | results/runs/2026-12-18-frontier-contrast.json | 200 | 0 | .156 | −.407 | word_counter_reply, −.390 [−.454, −.332]; half_yes_no, −.403 [−.430, −.373]; usual_mix, −.404 [−.433, −.373] | PENDING | 43 of 46 | 47 of 49 |
| Claude Opus 5.5 | Model | shuffled | B | results/runs/2026-12-18-frontier-contrast.json | 200 | 3 | .209 | −.354 | word_counter_reply, −.337 [−.409, −.271]; half_yes_no, −.350 [−.390, −.304]; usual_mix, −.351 [−.391, −.305] | PENDING | 41 of 45 | 45 of 47 |
| Gemini 4 Carbon | Model | shuffled | B | results/runs/2026-12-18-frontier-contrast.json | 200 | 0 | .168 | −.395 | word_counter_reply, −.378 [−.443, −.317]; half_yes_no, −.391 [−.421, −.359]; usual_mix, −.392 [−.423, −.360] | PENDING | 40 of 46 | 45 of 49 |
| Claude Fable 5.2 | Model | shuffled | B | results/runs/2026-12-18-frontier-contrast.json | 200 | 1 | .166 | −.396 | word_counter_reply, −.380 [−.446, −.318]; half_yes_no, −.392 [−.419, −.360]; usual_mix, −.394 [−.422, −.360] | PENDING | 43 of 46 | 47 of 48 |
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
