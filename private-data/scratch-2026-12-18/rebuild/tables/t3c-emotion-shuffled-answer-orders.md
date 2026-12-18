# T3c. Emotion, shuffled answer orders

Emotion, shuffled answer orders. 300 reused rows from the pilot's item set, full view. Every row here is exploratory, since these items were seen before the freeze (protocol section 20). Lower loss is better. The primary yardstick is type_mix, and the minus column is a point difference from it on the same rows. A saved comparison is the run file's own paired bootstrap. A row rescored from answers an earlier file saved appears once, under that file. Rank sets need per-row scores and stay PENDING until the version 3 analysis runs, which lists them in its own table. PENDING rows are planned models with no saved row in this order and carry no value.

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
| GPT-4.1 mini | Model | shuffled | A | results/runs/2026-12-18-shuffled-cei.json | 300 | 0 | .987 | +.153 | type_mix, +.153 [.123, .182]; usual_mix, +.133 [.107, .160]; even_split, +.112 [.088, .136] | PENDING |
| Claude Haiku 4.5 | Model | shuffled | A | results/runs/2026-12-18-shuffled-cei.json | 300 | 5 | .934 | +.099 | type_mix, +.099 [.070, .130]; usual_mix, +.080 [.053, .108]; even_split, +.059 [.033, .086] | PENDING |
| DeepSeek V4.1 Flash | Model | shuffled | A | results/runs/2026-12-18-shuffled-cei.json | 300 | 0 | .887 | +.052 | type_mix, +.052 [.029, .076]; usual_mix, +.033 [.012, .054]; even_split, +.012 [−.009, .032] | PENDING |
| Gemma 4 31B | Model | shuffled | A | results/runs/2026-12-18-shuffled-cei.json | 300 | 4 | 1.062 | +.228 | type_mix, +.228 [.184, .271]; usual_mix, +.209 [.167, .249]; even_split, +.187 [.147, .226] | PENDING |
| GPT-4o mini | Model | shuffled | A | results/runs/2026-12-18-shuffled-cei.json | 300 | 0 | .892 | +.058 | type_mix, +.058 [.039, .077]; usual_mix, +.039 [.024, .054]; even_split, +.017 [.005, .029] | PENDING |
| GPT-4o | Model | shuffled | A | results/runs/2026-12-18-shuffled-cei.json | 300 | 0 | .904 | +.070 | type_mix, +.070 [.044, .096]; usual_mix, +.050 [.027, .075]; even_split, +.029 [.007, .051] | PENDING |
| Claude Opus 4.5 | Model | shuffled | A | results/runs/2026-12-18-shuffled-cei.json | 300 | 10 | 1.033 | +.198 | type_mix, +.198 [.159, .237]; usual_mix, +.179 [.142, .216]; even_split, +.158 [.122, .193] | PENDING |
| GPT-6.3 Astra | Model | shuffled | B | results/runs/2026-12-18-shuffled-cei.json | 300 | 1 | 1.009 | +.175 | type_mix, +.175 [.137, .213]; usual_mix, +.156 [.120, .190]; even_split, +.134 [.100, .168] | PENDING |
| Claude Opus 5.5 | Model | shuffled | B | results/runs/2026-12-18-shuffled-cei.json | 300 | 3 | .949 | +.115 | type_mix, +.115 [.080, .149]; usual_mix, +.095 [.063, .127]; even_split, +.074 [.043, .105] | PENDING |
| Gemini 4 Carbon | Model | shuffled | B | results/runs/2026-12-18-shuffled-cei.json | 300 | 0 | 1.012 | +.178 | type_mix, +.178 [.141, .214]; usual_mix, +.158 [.126, .192]; even_split, +.137 [.104, .170] | PENDING |
| Claude Fable 5.2 | Model | shuffled | B | results/runs/2026-12-18-shuffled-cei.json | 300 | 0 | .952 | +.118 | type_mix, +.118 [.085, .151]; usual_mix, +.099 [.068, .129]; even_split, +.077 [.047, .108] | PENDING |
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
