# TL. Letter-scored local models

Letter-scored local models in their own table, never ranked with direct forecasts (precedent P13). Letter share is the next-word probability on the answer letters, and order shift is how far the forecast moves when the letter order flips. Averaging the two orders flattens forecasts, so a model that only prefers a position lands on the even split.

| Model | Test | Loss | Even split | Letter share | Order shift |
| --- | --- | --- | --- | --- | --- |
| GPT-2 (2019) | Emotion | 1.084 | .875 | .027 | .818 |
| Mistral 7B Instruct v0.2 (2023) | Emotion | 1.222 | .875 | .241 | .609 |
| GPT-2 (2019) | Flipped meaning | .907 | .875 | .033 | .832 |
| Mistral 7B Instruct v0.2 (2023) | Flipped meaning | 1.568 | .875 | .691 | .709 |
| GPT-2 (2019) | Sarcasm | .502 | .500 | .012 | .788 |
| Mistral 7B Instruct v0.2 (2023) | Sarcasm | .928 | .500 | .585 | .184 |
| GPT-2 (2019) | Indirect answers | 1.030 | .875 | .033 | .833 |
| Mistral 7B Instruct v0.2 (2023) | Indirect answers | 1.498 | .875 | .733 | .667 |
