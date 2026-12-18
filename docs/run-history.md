# Record of the public pilot

**17 December 2026 on the host.** Direct hosted collection has ended. The provider runs used one independent user message per distinct prompt, version 2 and temperature 0. No tools, agent loops, examples, reasoning prompts, new annotation, or training. All systems saw the same task text. Their service-specific chat templates remain a source of variation.

## Costs and coverage

| Service and exact request ID | Input / output tokens | Returned / attempts | Estimated USD |
| --- | ---: | ---: | ---: |
| [OpenAI](https://developers.openai.com/api/docs/models/gpt-4.1-mini) · `gpt-4.1-mini-2025-04-14` | 296,023 / 27,179 | 1,944 / 1,945 | .1619 |
| [Anthropic](https://platform.claude.com/docs/en/models/haiku-4-5/overview) · `claude-haiku-4-5-20251001` | 327,460 / 43,475 | 1,944 / 1,944 | .5448 |
| [Sail](https://www.sailresearch.com/pricing) · `deepseek-ai/DeepSeek-V4.1-Flash-1214` | 294,852 / 39,532 | 1,944 / 1,952 | .0384 |
| [Ollama Cloud](https://ollama.com/pricing) · `gemma4:31b` | 323,665 / 42,188 | 1,944 / 1,944 | .0622 |

**Estimated total $0.8073** for 7,776 returned generations. Measured usage times listed input/output dollars per million at the time of testing, respectively 0.40/1.60, 1/5, 0.09/0.30 and 0.14/0.40. The estimate omits discounts, plan credits, taxes and any charge for nine transport attempts with no usage record. Check the actual service statements for billed amounts. The run reserved a cent per attempt and stopped below 7,800 reservations. It was never configured to use the entire user allowance.

Per provider, 1 original check + 98 distinct development prompts + 500 Circa + 599 CEI + 511 CSC + 200 enriched Circa + 20 repeat/order controls + 12 fictional interpretations + 3 fictional replies = 1,944. All planned prompts returned a first usable transport response. Retried only connection failures. The 7,776 returns include malformed responses.

The smoke run was sequential per provider. Subsequent runs paced starts at least 450 ms apart per service with at most two outstanding requests per provider, four on Sail. Timeout 40 seconds, transient network failure retry only, no repeat for a bad forecast. A host interruption during CSC extended elapsed times. Provider identifiers matched requested names, though the Gemma tag can move. No seed or deterministic guarantee. The cap was 128 output tokens except the first fictional object prompt at 220. OpenAI Chat Completions used store=false, Anthropic Messages used API version 2023-06-01, Sail Chat Completions disabled reasoning and Ollama chat used think=false and stream=false.

Public research text and invented conversations went to the selected services. No labels, names of annotators, private messages, credentials in prompts, or files were sent. See [OpenAI data policy](https://developers.openai.com/api/docs/guides/your-data), [Anthropic retention](https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data), [Sail policy](https://www.sailresearch.com/support) and [Ollama privacy](https://ollama.com/privacy). Keep the run records private. Follow the [data card](data-card.md) and [CEI attribution and license](https://github.com/jon-chun/cei-tom-dataset-base/blob/ef39daebccc0012cef7fc6970c96fbaac7808050/DATASHEET.md) before any subsequent use.

## Post hoc controls

Reversed the choice list on the first full question in each of the ten primary settings. Compared to a second unchanged request against the original forecast. Undo the reversal before calculating half the sum of absolute probability changes (total variation). A value of .20 means twenty percentage points of probability moved. The groups are small. These checks show a potential source of instability.

| System | Unchanged repeat | Reversed order |
| --- | ---: | ---: |
| GPT-4.1 mini | .050 | .212 |
| Claude Haiku 4.5 | .000 | .295 |
| DeepSeek V4.1 Flash | .097 | .219 |
| Gemma 4 31B | .010 | .203 (9 valid) |

The [diagnostic script](../diagnostics.py) also generates a fictional conversation about a cake. A schema using label strings yielded **0/24 valid** three-axis responses. The common replacement requested a flat ten-integer array. **24/24** then passed. All attempts are retained locally. All twelve fresh replies met the 25-word constraint by whitespace count. No one rated reply quality. These observations demonstrate format sensitivity. The invented example has no empirical truth key.

## Reproduce and audit

Use the [manifest](../study.toml), [versioned controls](comparison.md) and [strict grading code](../grade.py) with Python 3.12.14. The main protocol was committed at `c6c4e50` before the main hosted tests and the exploratory challenge at `7694e3a`. The direct run used the Python standard library, not Inspect for transport. Inspect 0.3.298 passed local smoke and export tests. The two separate [MLX](https://github.com/ml-explore/mlx-lm) diagnostics used mlx-lm 0.32.2, mlx 0.32.5, transformers 5.27.1, Apple M4 Pro, 4-bit [Qwen3 0.6B](https://huggingface.co/mlx-community/Qwen3-0.6B-4bit) and [Qwen3 4B Instruct 2507](https://huggingface.co/mlx-community/Qwen3-4B-Instruct-2507-4bit). The manifest pins their revisions. Only local safetensors and tokenizer files were loaded. No external code was loaded from model repositories.

AI agents implemented and independently reviewed the selection, protocol, scoring and results, and wrote draft text. Cross-checking by another agent is not independent human validation. This is a private exploratory analysis of public data. No publication, ethics approval, preregistration or new reader study is claimed.
