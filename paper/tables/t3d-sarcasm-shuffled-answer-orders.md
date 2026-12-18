# T3d. Sarcasm, shuffled answer orders

Sarcasm, shuffled answer orders. 256 reused rows from the pilot's item set, full view. Every row here is exploratory, since these items were seen before the freeze (protocol section 20). Lower loss is better. The primary yardstick is situation_rate, and the minus column is a point difference from it on the same rows. A saved comparison is the run file's own paired bootstrap. A row rescored from answers an earlier file saved appears once, under that file. Rank sets need per-row scores and stay PENDING until the version 3 analysis runs, which lists them in its own table. PENDING rows are planned models with no saved row in this order and carry no value.

| Row | Kind | Order | Settings class | Source | Rows | Unusable | Loss | Minus primary yardstick | Saved comparison [95%] | Rank set |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Even split | Yardstick |  |  | results/references.json | 256 |  | .500 |  |  |  |
| Usual mix | Yardstick |  |  | results/references.json | 256 |  | .483 |  |  |  |
| Usual rate in the same situation | Yardstick |  |  | results/references.json | 256 |  | .462 |  |  |  |
| Situation rate pulled toward the usual mix | Primary yardstick |  |  | results/references.json | 256 |  | .448 |  |  |  |
| Readers predicting each other | Reference no model can reach |  |  | docs/methods-audit.md, M10 |  |  | .460 |  |  |  |
| Noise floor | Reference no model can reach |  |  | docs/methods-audit.md, M10 |  |  | .345 |  |  |  |
| GPT-4.1 mini | Model | shuffled | A | results/runs/2026-12-18-shuffled-csc.json | 256 | 0 | .546 | +.098 | situation_rate, +.098 [.043, .152]; situation_mix, +.084 [.025, .142]; usual_mix, +.063 [.010, .117]; even_split, +.046 [−.009, .103] | PENDING |
| Claude Haiku 4.5 | Model | shuffled | A | results/runs/2026-12-18-shuffled-csc.json | 256 | 0 | .490 | +.042 | situation_rate, +.042 [−.003, .086]; situation_mix, +.028 [−.023, .078]; usual_mix, +.007 [−.035, .048]; even_split, −.010 [−.051, .031] | PENDING |
| DeepSeek V4.1 Flash | Model | shuffled | A | results/runs/2026-12-18-shuffled-csc.json | 256 | 0 | .444 | −.004 | situation_rate, −.004 [−.046, .037]; situation_mix, −.018 [−.064, .026]; usual_mix, −.039 [−.080, .003]; even_split, −.056 [−.099, −.012] | PENDING |
| Gemma 4 31B | Model | shuffled | A | results/runs/2026-12-18-shuffled-csc.json | 256 | 0 | .476 | +.028 | situation_rate, +.028 [−.018, .074]; situation_mix, +.014 [−.034, .061]; usual_mix, −.007 [−.057, .042]; even_split, −.024 [−.077, .029] | PENDING |
| GPT-4o mini | Model | shuffled | A | results/runs/2026-12-18-shuffled-csc.json | 256 | 0 | .487 | +.039 | situation_rate, +.039 [−.002, .079]; situation_mix, +.025 [−.022, .070]; usual_mix, +.004 [−.035, .043]; even_split, −.013 [−.048, .023] | PENDING |
| GPT-4o | Model | shuffled | A | results/runs/2026-12-18-shuffled-csc.json | 256 | 0 | .518 | +.069 | situation_rate, +.069 [.017, .122]; situation_mix, +.056 [.000, .111]; usual_mix, +.035 [−.019, .089]; even_split, +.018 [−.031, .066] | PENDING |
| Claude Opus 4.5 | Model | shuffled | A | results/runs/2026-12-18-shuffled-csc.json | 256 | 0 | .444 | −.004 | situation_rate, −.004 [−.044, .035]; situation_mix, −.018 [−.061, .024]; usual_mix, −.039 [−.079, .002]; even_split, −.056 [−.101, −.011] | PENDING |
| GPT-6.3 Astra | Model | shuffled | B | results/runs/2026-12-18-shuffled-csc.json | 256 | 0 | .400 | −.049 | situation_rate, −.049 [−.088, −.011]; situation_mix, −.062 [−.104, −.023]; usual_mix, −.083 [−.125, −.040]; even_split, −.100 [−.145, −.056] | PENDING |
| Claude Opus 5.5 | Model | shuffled | B | results/runs/2026-12-18-shuffled-csc.json | 256 | 0 | .386 | −.063 | situation_rate, −.063 [−.093, −.034]; situation_mix, −.076 [−.111, −.044]; usual_mix, −.097 [−.128, −.066]; even_split, −.114 [−.150, −.079] | PENDING |
| Gemini 4 Carbon | Model | shuffled | B | results/runs/2026-12-18-shuffled-csc.json | 256 | 0 | .458 | +.010 | situation_rate, +.010 [−.030, .049]; situation_mix, −.004 [−.047, .038]; usual_mix, −.025 [−.068, .018]; even_split, −.042 [−.091, .008] | PENDING |
| Claude Fable 5.2 | Model | shuffled | B | results/runs/2026-12-18-shuffled-csc.json | 256 | 0 | .393 | −.055 | situation_rate, −.055 [−.088, −.024]; situation_mix, −.069 [−.106, −.034]; usual_mix, −.090 [−.123, −.056]; even_split, −.107 [−.145, −.069] | PENDING |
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
