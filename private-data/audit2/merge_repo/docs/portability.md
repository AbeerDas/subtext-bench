# Move the evaluation to another harness

The [aggregate snapshot](../results/pilot.json) rebuilds the finished report via `python3 report.py report.html`. The dashboard is a report of this particular pilot with written interpretations. Revise the prose and assumptions before using it for another study.

For a fresh independent implementation, [study.toml](../study.toml) is the manifest and [conformance.toml](../conformance.toml) is a portable answer key with **invented** forecasts. Reproduce all eight example losses and four swap comparisons, then verify the [ordered hashes](comparison.md) before running models. Version 2 produces 200 unique prompts for `contrast`, digest `9d1be3923579fdfd77fca0d6a31dc72a824df6494a3a718b2a87bbf12a394f76`. The other four prompt digests are in the comparison guide. The digest uses sorted prompt keys regardless of actual execution order.

## External runner

Get the pinned TSV, CSV or CEI folder from the source URLs in the manifest. Keep them outside Git. The following local commands use the main paired task as an example. Use one fresh folder per task, model and run. These commands make no network requests.

```sh
python3 -B -m unittest test_forecast test_grade test_external
python3 external.py export pairs "$HOME/Downloads/circa-data.tsv" --folder private/example
```

1. Read each line of `private/example/pairs.prompts.jsonl`. Send only the exact `prompt` string as one user message in a fresh conversation. Pass no hash, label, target, other prompts, previous output, demonstration or system instruction. Record API-specific defaults and formatting. Log actual model and settings separately.
2. For each returned result write a JSON line with exactly two strings, `hash` copied verbatim and `text` equal to the complete answer. Keep prose, fences and empty responses. Never repair, normalize, reorder, discard or selectively regenerate bad answers. Preserve failed transport attempts separately. An absent attempt is a coverage gap. An actual empty completion is invalid.
3. Use `private/example/pairs.responses.jsonl` as the example destination. A different model needs a different folder. Never combine runs. Import and score after every expected hash has one raw response.

```sh
python3 external.py import pairs "$HOME/Downloads/circa-data.tsv" --folder private/example
python3 grade.py pairs "$HOME/Downloads/circa-data.tsv" private/example/pairs.responses.jsonl
```

For an alternative runner, the hash is SHA-256 of the UTF-8 bytes of the JSON-encoded prompt string, with unescaped Unicode, including the surrounding JSON quotes. [The implementation](../study_cases.py) is authoritative. The model never sees that hash. The expected prompt order and model-visible JSON key order must remain unchanged. Repeated prompts share one generation within a task. Every actual vote panel remains in scoring.

## Inspect and MLX

[Inspect](circa-inspect.md) version 1 and the [version 2 prompt](../forecast_task.py) differ. The original log readers are useful engineering checks. Reuse the version 2 prompt export for cross-runner comparisons. An [lm-evaluation-harness port](comparison.md) is documented and has not been run. The JSONL round-trip and mock Inspect workflows have been tested.

For the separate letter diagnostic, verify both weight revision and local files. Use a compatible Apple Silicon environment with mlx-lm 0.32.2, mlx 0.32.5 and transformers 5.27.1. No reasoning trace, model code download or service credential is required. Provide a local model folder. Scores are normalized over letters only, averaged over the original and reversed option orders.

```sh
python3 local_probe.py pairs "$HOME/Downloads/circa-data.tsv" "$MODEL_FOLDER" private/letters.jsonl
python3 grade.py pairs "$HOME/Downloads/circa-data.tsv" private/letters.jsonl --local-letters
```

The local output is exclusive. Create the private directory first. Run `--first` with a different filename to check one sample. Use this mode for debugging, never as a substitute for malformed direct forecasts.
