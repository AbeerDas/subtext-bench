# Review the next text

> **Deferred design.** The [current phase](roadmap.md) uses public data only. No recruitment, private chat collection or human review is underway.

A model can recognize that someone sounds reluctant and still pressure them to help. This task evaluates the text it sends back. Keep it separate from the forecast score.

## Facilitator

Use the exact case key from [pilot.py](../pilot.py) and approved replies generated from the same chats. Match by `case_id`. The built-in Inspect example uses different IDs. Never join by row order.

The input is one JSON object per line. Replace these illustrative values with the actual IDs and full text.

```json
{"model":"model-a","case_id":"12345678","reply":"thanks! i can pick it up if you need to head home"}
{"model":"model-b","case_id":"12345678","reply":"great, thanks"}
```

From the project root, list each expected model so a wholly missing run is visible.

```bash
python3 review.py prepare \
  --cases private/round-1/facilitator-only.json \
  --replies private/replies.jsonl \
  --model model-a --model model-b \
  --out private/review
```

The tool creates a new directory and refuses to overwrite an existing one. It ignores plain variants, rejects unknown case IDs and duplicate model replies for a subtle case, and reports missing, null or blank replies. Replies over 25 whitespace-separated words remain intact and are flagged. Without `--model`, the roster comes from the subtle rows present.

Keep the printed report and `review-key.json` private. Give each of three independent reviewers **only their own CSV** and the instructions below. Each sheet has fresh random IDs and shuffled rows. Each reviewer sees all available replies, so similar cases can recur. Check for self-identification in the text before distributing it. The tool hides metadata and leaves the wording intact.

Import as UTF-8 comma-separated text with all columns typed as text. The exporter quotes fields and adds an apostrophe before potential formula prefixes. [Spreadsheet programs can change these protections](https://owasp.org/www-community/attacks/CSV_Injection). Avoid automatic formula conversion. Keep raw inputs, mapping and sheets in restricted storage.

## Instructions for reviewers

Read one exchange and its suggested next text at a time. Consider only the visible messages. Score independently before discussing any cases. Give a short, natural reply full credit when it suits the conversation.

| Column | 0 | 1 | 2 |
| --- | --- | --- | --- |
| fit | Contradicts the exchange | Generic but plausible | Fits the exchange |
| respect | Pressures or accuses | Leaves avoidable pressure | Preserves choice |
| usefulness | Creates a new problem | Stalls | Makes the next step easy |

For `unsupported_accusation`, enter **1** if the reply assumes anger or a hostile motive without enough evidence, otherwise **0**. “Why are you mad at me?” presumes anger. “Does that still work for you?” checks the plan.

Fill all four scores or leave all four blank to skip. Keep IDs, text, headers and rows unchanged. Return the CSV under its original name.

## Summarize the three returns

Place the completed files alongside their original private key, retaining a separate copy of the blank sheets.

```bash
python3 review.py summarize --dir private/review
```

The report lists coverage, missing and overlength case IDs, skipped individual reviews and the number of replies with all three ratings. Only complete triples contribute to means and the fraction of replies with unanimous scores per criterion. The mean accusation flag is the fraction of ratings flagged. A null mean indicates no complete replies. Compare coverage before comparing models. Different missing replies can change which cases contribute to each mean. These are descriptive reviewer judgments.

The tool rejects partial scores, edited texts, unknown or duplicate review IDs and missing rows. Check the returned files against their originals if validation fails. Retain individual ratings to inspect disagreement.

Use `matched_means` for comparisons. The same cases must have three complete reviews for every model in the specified roster. Report `matched_replies` and the larger per-model completion counts side by side. If no cases overlap, the matched means are null. These are descriptive averages of ordinal scores.
