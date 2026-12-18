# Record a model run

> **Pilot update.** This page records earlier planning or source-specific checks. See the [completed results](results.md), [three-source protocol](pilot-protocol.md) and [run history](run-history.md) for current evidence.

Make one private record per run under `private/`. A second person should be able to reconstruct the run from it without being given a secret. Fill this in before testing the study split. Preserve failed records.

| Record | Fill in |
| --- | --- |
| Research question and status | Development, exploratory or frozen comparison. Prior exposure and any deviations |
| Code and inputs | Git commit, task version, dataset revision, SHA-256, selected ID list digest, independent group key and split |
| Model | Provider or local server, requested and resolved model ID, snapshot date, tokenizer and quantization if relevant |
| Environment | Date, Python and Inspect versions, OS, dependency lock digest, hardware if local |
| Prompt | Exact system and user text, option order, examples, format constraints, visible history and input digest. Preserve privately if text is included. |
| Sampling | Temperature, seed if supported, token limit, reasoning setting, cache, tools, epochs, retries, timeout, concurrency and defaults left to the service |
| Permissions | Who can process the text, retention, storage, cost ceiling and stop rule. Never put a key or credential here. |
| Coverage | Planned, attempted, returned, malformed, refused, transport failure, duplicate and missing counts. Name every exclusion and keep first answers. |
| Scores | Per-situation tables, valid-only and penalized losses, aggregation weights, paired differences, reference methods, dependence and uncertainty |
| Resources | Wall time, input/output/billed reasoning tokens, cache charges, currency, price date and actual spend |
| Audit trail | Local paths and checksums of logs, export, aggregate report, sample review, reviewer and changes after first run |

## First run checklist

1. Choose a non-sensitive task and check a scripted or mock example. Verify the model receives only intended inputs. Check that a malformed answer is not treated as a genuine “unclear” vote.
2. For an authorized provider, run one development sample. Inspect [the viewer](https://inspect.aisi.org.uk/log-viewer.html) locally. Confirm the prompt, token counts, stop reason, raw output and scorer agree. A first call is a rough cost check. Repeat on a small range of message lengths before a large batch.
3. Multiply mean billed tokens by each price per million and divide by one million, then multiply by planned calls. Account separately for retries, caching, reasoning billing and fixed charges. Enforce the budget with provider controls where supported.
4. Freeze the run before comparing outputs. Use the same data, case IDs, interpretation and task across models. Prefer comparable settings over unsupported flags. Document any difference in feature support. Model versions and operating settings together define the system compared.
5. Compare logs with the intended ID list. Trace examples from each outcome type, including short answers, disagreement, invalid JSON and possible refusals. For a quality audit, draw a reproducible random subset in addition to error-focused examples. Correct the harness and rerun all systems if it caused the failure.
6. Never use the pilot's results to tune a prompt and then present those same items as fresh confirmation. If a model does not distinguish interpretations, retain its results. If text-only evidence is weak, say so.

## Results table to fill

| Snapshot | View | Families | Cases | Valid | Invalid | Errors | Valid loss | Penalized loss | Cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pending | Full public Circa smoke sample | 10 | 100 planned | — | — | — | — | — | — |

No hosted model result is recorded here. For completed non-LLM comparisons see [the text baselines](public-baselines.md). For the precise public scoring convention see [the Inspect task](circa-inspect.md).
