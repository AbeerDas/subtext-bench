# T6. The first pilot, reproduced

The first pilot reproduced from results/pilot.json, fixed answer order, prompt version 2, thinking off at temperature 0. The context gain is full view minus reply-only view on indirect answers, negative favouring context. A historical panel, never compared with shuffled rows.

| Model | Indirect, reply only | Indirect, question and reply | Indirect, full | Context gain [95%] | Flips both right | Emotion | Sarcasm |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GPT-4.1 mini | .820 | .606 | .591 | −.229 [−.286, −.168] | 14 of 46 | .997 | .572 |
| Claude Haiku 4.5 | .696 | .502 | .516 | −.179 [−.251, −.108] | 15 of 46 | .920 | .512 |
| DeepSeek V4.1 Flash | .804 | .474 | .534 | −.270 [−.353, −.191] | 13 of 46 | .946 | .442 |
| Gemma 4 31B | 1.416 | .480 | .464 | −.952 [−1.107, −.793] | 19 of 45 | 1.016 | .471 |
