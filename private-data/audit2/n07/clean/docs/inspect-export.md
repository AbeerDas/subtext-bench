# From one saved Inspect run to a results file

**Start with the fictional example or public data cleared for this use.** Use [public_circa.py](../public_circa.py) to examine an original Circa TSV locally. It has its own reader categories and runs independently of these generation tasks. No recruitment or private conversations are needed. The reader study is deferred. These two tasks forecast how people might interpret a request and write the next text. A public dataset’s existing labels may address a different question. Do not rebrand those labels as willingness votes.

## Export a saved run locally

Follow the [Inspect field guide](inspect-field-guide.md) for the environment and fictional example. After a generation task finishes, use the local filesystem path to the saved file under the log directory. If Inspect shows a file URI, select the corresponding local path. The exporter requires the pinned [Inspect package](../requirements.txt). It reads through the [Inspect log API](https://inspect.aisi.org.uk/eval-logs.html), without calling the model, resolving remote logs or running a scorer.

```bash
python inspect_export.py "${READ_LOG:?Set READ_LOG to one local read_subtext .eval file}" \
  --out private/run-a/forecasts.jsonl
python inspect_export.py "${REPLY_LOG:?Set REPLY_LOG to one local reply_to_sam .eval file}" \
  --out private/run-a/replies.jsonl
```

Use one successful log per command, one task, one model and one epoch. Choose new destinations for each run. The exporter refuses duplicate IDs, multiple epochs, empty logs, existing destinations, cancelled runs and unrelated tasks, including the scripted replay. A limited run can succeed with just one example. Compare its **actual case IDs** with the planned list before using it in any analysis.

Each JSONL line contains one observation. Here are two invented outputs from separate files.

```json
{"model":"provider/example","case_id":"1","forecast":{"commitment":[80,10,0,10],"willingness":[35,45,20],"irritation":[10,60,30]}}
```

```json
{"model":"provider/example","case_id":"1","reply":"thanks, i can grab it if that’s easier"}
```

The array order comes from [AXES](../pilot.py). A forecast needs exactly the three named arrays of nonnegative integers, each totaling 100. Explanations, Markdown fences, duplicate object keys, decimals and partial forecasts fail validation. A failed forecast becomes `null`. Missing or errored replies also become `null`. Nonempty replies retain their original wording, including replies over the requested length. Keep the log privately to separate refusals, output format errors and technical failures.

The file omits input chats, annotations, hidden conditions, keys and traces. Replies may still repeat the input. Keep exported files restricted. Store a separate private run record with the source revision, input revision, task name and version, exact model, settings, date, log path, expected case IDs and exclusions. Keep repeat runs separate. The exporter never chooses between runs.

## Optional reviewed input

[Version 1.0.0 of the prompts](../tasks.py) defaults to the fictional cake exchange. The default ID numbers are local to that example. To practice with stable IDs, run `python pilot.py --out private/example` and use `private/example/model-input.jsonl` as the input path for both tasks. This writes the fictional exercise locally. Leave the reader sheets unused. For other situations use a local UTF-8 JSONL file containing one object per line with exactly three fields. This invented example shows the shape.

```json
{"case_id":"00813","chat":"jo: can you get the keys?\nsam: sure i guess","variant":"subtle"}
```

- `case_id` is a unique nonempty string. The exporter keeps leading zeros. Preserve the same IDs across providers.
- `chat` contains the complete visible conversation ending with the request and answer. The program preserves it. Review every chat for sensitive content before use.
- `variant` is `subtle` or `plain`. The reply task selects only subtle rows. Only the chat plus the task instruction enters the prompt. No votes, labels, author notes or facilitator keys belong in this file.

Both `input_path` and `allow_reviewed=true` are required to switch away from the built-in example. The flag records an intentional choice. It cannot verify permissions or detect private details in text. Use a file only if you have reviewed its provenance and permission for processing by the selected provider. The [task parameters](https://inspect.aisi.org.uk/tasks.html) and path may appear in logs.

The following optional commands send **every matching chat** to the configured provider and can incur charges. Test a connection on the fictional example first. Use distinct output directories, a single epoch and the same frozen file for all models.

```bash
: "${MODEL:?Set MODEL to a provider/model identifier}"
inspect eval tasks.py@read_subtext --model "$MODEL" --no-score \
  -T input_path=private/model-input.jsonl -T allow_reviewed=true \
  --max-connections 1 --max-retries 1 --no-log-model-api --log-dir logs/run-a/read
inspect eval tasks.py@reply_to_sam --model "$MODEL" --no-score \
  -T input_path=private/model-input.jsonl -T allow_reviewed=true \
  --max-connections 1 --max-retries 1 --no-log-model-api --log-dir logs/run-a/reply
```

**Verification.** Standard-library unit tests exercise the forecast parser and export rules against simulated log records. The optional Inspect tests check prompts, case IDs, versioning, the reviewed-input gate and a saved mock-model log. Run them with `python -m unittest -v test_subtext.TestInspect` after installing Inspect. A real Inspect log round trip and provider calls were not executed during this review.
