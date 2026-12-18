# Running Subtext with Inspect AI

> **Pilot update.** This page records earlier planning or source-specific checks. See the [completed results](results.md), [three-source protocol](pilot-protocol.md) and [run history](run-history.md) for current evidence.

**Start by reproducing 0.445.** That number checks the scoring arithmetic on three scripted answers. It says nothing about any model. Then look at the two model tasks. One asks what people would hear. The other asks what Jo would actually say next.

For the public benchmark, go directly to [the 100-example Circa task](circa-inspect.md). This guide uses the fictional exchange. The first research phase uses public material, with any new reader study deferred. See [exporting logs and selecting reviewed data](inspect-export.md) for the optional file path.

An [Inspect task](https://inspect.aisi.org.uk/tasks.html) combines a dataset of examples, a solver that produces an answer and, when available, a scorer that evaluates the answer. A log records what happened. An evaluation can finish successfully with no scores.

| Entry point | Input and output | How to check it |
| --- | --- | --- |
| [subtext_demo.py](../subtext_demo.py) | Three histories, one hedged reply, scripted willingness forecasts | Compare the numbers below. The optional Inspect replay puts invented votes in the scorer’s target. |
| [tasks.py](../tasks.py) · `read_subtext` | Three histories × two phrasings. Each of six prompts asks for three probability distributions. | Check the JSON and label order. There are no observed votes in this task. |
| [tasks.py](../tasks.py) · `reply_to_sam` | Three histories with the hedged reply. Each prompt asks Jo to respond in 25 words or fewer. | Review the text separately. The prompt contains no earlier forecast. The length instruction is a request, not an enforced limit. |
| [pilot.py](../pilot.py) | Authored situations become balanced reader sheets and a private assignment key. | Check assignment counts. Generating sheets does not change either model task. |

## 1. Check the arithmetic and replay

Run commands from the project root. Start with the standard library.

```bash
python3 subtext_demo.py
python3 -m unittest -v
```

The preview should give losses of **0.355, 0.340 and 0.640**. A forecast matching a split vote can still have positive loss because each reader voted for one option. See [the worked calculation](measurement.md). A skipped optional test means the Inspect path still needs checking.

To see a real log of those scripted predictions, use a clean Python 3.12 environment. The package installation needs network access. The replay needs no provider key.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip show inspect-ai
python -m unittest -v
python subtext_demo.py --inspect
inspect view --no-trust-content
```

Open `scripted_subtext_demo` in the [local viewer](https://inspect.aisi.org.uk/log-viewer.html). The replay uses `mockllm/model` and writes predetermined answers by sample ID. Check that all three samples completed and the mean is 0.445. Read one input, the assistant output, the target counts and the score explanation. The task is defined inside the Python function, so use the script entry point for this replay.

**Verification scope, December 17, 2026.** The offline calculation, invalid-input checks, six-view expansion and balanced assignment checks passed during this review. Inspect was unavailable in the review environment. The Inspect commands and log snippet below were checked against the documentation, without executing Inspect, installing agent plugins, or contacting model providers. A future study of reader judgments would need independent votes on the actual chats.

## 2. Try one fictional example on two providers

This step is optional and can cost money. The example uses the [OpenAI and Anthropic adapters](https://inspect.aisi.org.uk/providers.html). Install only the adapters you intend to use. Configure the corresponding API keys locally, using `OPENAI_API_KEY` and `ANTHROPIC_API_KEY` for these two. Set `MODEL_A` and `MODEL_B` to accessible, preferably versioned names in the form `openai/model-id` and `anthropic/model-id`. The variables hold **model identifiers**, never keys.

```bash
python -m pip install openai anthropic
: "${MODEL_A:?Set MODEL_A first}" "${MODEL_B:?Set MODEL_B first}"
inspect eval tasks.py@read_subtext --model "$MODEL_A,$MODEL_B" \
  --limit 1 --no-score --max-connections 1 --max-retries 1 \
  --no-log-model-api --log-dir ./logs/first-read
inspect eval tasks.py@reply_to_sam --model "$MODEL_A,$MODEL_B" \
  --limit 1 --no-score --max-connections 1 --max-retries 1 \
  --no-log-model-api --log-dir ./logs/first-reply
inspect view --log-dir ./logs --no-trust-content
```

Expect four sample attempts across both models and tasks before retries. `--limit 1` picks the first example per model, so this checks the connections and prompts only. Removing the limit yields nine sample attempts per model in the current demo. Concurrency and retry limits do not cap total spending. Check the provider’s price and usage limits first.

Before expanding, inspect one forecast by hand. In the label order defined in [pilot.py](../pilot.py), the three arrays must have lengths 4, 3 and 3. Each must contain nonnegative integers totaling 100. A forecast can put high probability on **yes**, **reluctant** and **no sign of irritation** at once. Requiring all ten numbers together to sum to 100 would throw away that distinction.

For a comparison, save the same input texts, label definitions and order, task revision, dataset revision, run date, exact model identifiers, adapter versions and effective generation settings. Record unsupported parameters and provider defaults. Record retries and how you handle refusals before looking at outcomes. The assignment seed in `pilot.py` only randomizes sheets. It cannot make model output deterministic. See [multiple models and per-model settings](https://inspect.aisi.org.uk/models.html) and the [CLI reference](https://inspect.aisi.org.uk/reference/inspect_eval.html).

## 3. Read logs without printing conversations

Keep logs in a restricted local directory. Inspect can record prompts, targets, model replies, metadata and errors. `--no-log-model-api` reduces raw API detail but still records errors and conversation content. Ignored paths in [the project configuration](../.gitignore) help prevent accidental commits. They provide no access control. Never publish a raw log, paste private transcripts into a grader, or submit participant messages to providers without permission for that use.

Use the [log API](https://inspect.aisi.org.uk/eval-logs.html) to read a header and individual score values. Point `LOG` at one local file reported by Inspect.

```bash
python - "${LOG:?Set LOG to a local .eval file}" <<'PY'
import sys
from inspect_ai.log import read_eval_log, read_eval_log_sample_summaries

path = sys.argv[1]
header = read_eval_log(path, header_only=True)
print(header.eval.task, header.eval.model, header.status)
if header.results is not None:
    print("completed", header.results.completed_samples)
if header.status == "success":
    for row in read_eval_log_sample_summaries(path):
        values = {k: s.value for k, s in (row.scores or {}).items()}
        print(row.id, values or "unscored")
PY
```

| Symptom | What to check |
| --- | --- |
| No score in a model log | Both model tasks collect outputs only. A real scorer needs validated reader counts. The replay’s invented counts cannot fill this gap. |
| The task appears stuck | In another terminal, use [`inspect ctl task list`](https://inspect.aisi.org.uk/control-channel.html). Check retries and errors before launching another paid run. |
| A model returns invalid JSON | Keep the raw response privately and mark the format failure. Distinguish refusal, empty answer, parser bug and provider error. Use the [missing-data plan](measurement.md). |
| A log contains unexpected content | Keep the viewer local and use plain-text rendering. Inspect [can execute task code during rescoring](https://inspect.aisi.org.uk/scoring-workflow.html). Only rescore trusted logs and code. |
| Results disagree across runs | Compare case membership, model versions, settings, prompt text and failures. Repeat an unchanged subset before attributing a difference to wording. |

## 4. Review before a future reader study

The project makes two good design choices. It separates interpretation from response generation, and it keeps the invented votes out of both model prompts. The following checks matter more than a larger model list.

1. **Keep IDs straight.** The scripted replay numbers three histories. The default generation tasks enumerate six views and retain only the hedged ones for replies. The reader sheets use randomized IDs. Never match these by position or a coincidentally equal number. The reviewed-file option uses stable string IDs. For a study, freeze one private mapping from family, history and wording to an opaque case ID. Verify every join against the exact visible text.
2. **Check the scorer against the question.** The demo’s `brier_loss` expects three labels. Commitment has four. A study scorer needs axis-specific validation, genuinely held-out votes and separate outputs for each axis. Test a correct distribution, confident error, split vote, invalid total, duplicate key, missing vote and missing family. Run a complete scripted case through the log reader as well.
3. **Check what readers and models actually see.** Align the model’s audience and label definitions with the [reader guide](annotation-guide.md). Keep alternative versions and writer intent hidden. Test a no-history baseline that keeps the request and reply. Include hedged but willing offers. Check whether a polished reply that pushes after a refusal scores poorly in blind review.
4. **Report effective sample size.** A simple mean works for the three replay cases. In a study, compare the same complete families across models. Keep variants together when estimating uncertainty. A standard error over individual chats treats related examples as independent. Follow the [study design](study-design.md) for the unit of comparison.

## 5. What to borrow from upstream

The sources below were reviewed on December 17, 2026. Links to `main` can change. The project pins [Inspect AI 0.3.298](https://pypi.org/project/inspect-ai/0.3.298/). The external workflows are reading material and are unnecessary for the demo.

| Source and provenance | Useful practice here |
| --- | --- |
| [Inspect AI](https://github.com/UKGovernmentBEIS/inspect_ai), UK AI Security Institute and Meridian Labs, MIT | Start with ordinary samples, a single generation and a transparent numeric [custom scorer](https://inspect.aisi.org.uk/custom-scorers.html) once votes exist. No sandbox is needed for text-only outputs. |
| [Meridian Labs’ Inspect Skills](https://github.com/meridianlabs-ai/inspect-skills), MIT | [Choose packages](https://github.com/meridianlabs-ai/inspect-skills/blob/main/plugins/inspect-skills/skills/map-inspect-packages/SKILL.md), [read one log](https://github.com/meridianlabs-ai/inspect-skills/blob/main/plugins/inspect-skills/skills/reading-logs/SKILL.md), [compare many logs](https://github.com/meridianlabs-ai/inspect-skills/blob/main/plugins/inspect-skills/skills/analyzing-logs/SKILL.md) or [monitor a running process](https://github.com/meridianlabs-ai/inspect-skills/blob/main/plugins/inspect-skills/skills/babysitting-evals/SKILL.md). Start with header and score summaries. Use `inspect_ai.analysis` for larger comparisons. |
| [Generality Labs’ agent skills](https://github.com/Generality-Labs/agent-skills), MIT | [Task design](https://github.com/Generality-Labs/agent-skills/blob/main/plugins/inspect-evals/skills/create-eval/SKILL.md), [test coverage](https://github.com/Generality-Labs/agent-skills/blob/main/plugins/inspect-evals/skills/ensure-test-coverage/SKILL.md) and [validity review](https://github.com/Generality-Labs/agent-skills/blob/main/plugins/inspect-evals/skills/eval-validity-review/SKILL.md) address different questions. Their workflows assume a generated package. Apply the reasoning to this small script project. |
| [Inspect Evals](https://github.com/UKGovernmentBEIS/inspect_evals), MIT, maintained by Generality Labs | [Best practices](https://github.com/UKGovernmentBEIS/inspect_evals/blob/main/BEST_PRACTICES.md) distinguish model behavior from infrastructure failures. The older [checklist](https://github.com/UKGovernmentBEIS/inspect_evals/blob/main/EVALUATION_CHECKLIST.md) links to the current [standalone template](https://github.com/Generality-Labs/inspect-evals-template). [Version 2.0.0](https://github.com/Generality-Labs/inspect-evals-template/blob/main/CHANGELOG.md) defaults to MIT for generated projects. Check the terms of each dataset separately. |
| [Promptfoo](https://github.com/promptfoo/promptfoo), MIT, and [OpenAI evaluation guidance](https://developers.openai.com/api/docs/guides/evaluation-best-practices) | The [Promptfoo evaluation workflow](https://github.com/promptfoo/promptfoo/blob/main/plugins/promptfoo/skills/promptfoo-evals/SKILL.md) tests graders against good and deliberately bad answers. Compare automated judgments with blind human judgments before relying on them. These checks work within Inspect too. |

**Registration is optional.** For a later paper, the [Inspect Evals Register](https://github.com/UKGovernmentBEIS/inspect_evals/blob/main/register/README.md) describes a public, installable project with a `pyproject.toml`, an Inspect dependency, pinned assets, discoverable tasks and an actual scorer. The submission issue asks for a paper link and a task file pinned to a full commit hash. [Static lint checks](https://github.com/Generality-Labs/inspect-evals-lint) can catch missing structure. They cannot tell whether five readers understood a label the same way. The present fictional generation tasks are teaching examples.
