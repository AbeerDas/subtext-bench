"""Exchange private JSONL with another harness. Runs no models or external commands."""
import argparse
import json
import os
from pathlib import Path
import tomllib

import forecast_task
import study_cases


def build_plan(task, source):
    """Regenerate the expected inputs from pinned data, independently of returned records."""
    spec = tomllib.loads(Path(forecast_task.__file__).with_name("study.toml").read_text("utf-8"))
    if spec["prompt_version"] != forecast_task.VERSION:
        raise ValueError("Prompt version mismatch")
    views = spec["tasks"][task]["views"]
    rows = study_cases.cases(task, source)
    return forecast_task.plan(task, rows, views), len(rows[0].options)


def export_prompts(path, plan):
    """Create a new owner-only file. Only the prompt is intended for the model."""
    path = Path(path)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as out:
        for digest, text in plan.items():
            out.write(json.dumps({"hash": digest, "prompt": text}, ensure_ascii=False) + "\n")


def _unique(fields):
    record = dict(fields)
    if len(record) != len(fields):
        raise ValueError("Repeated JSON field")
    return record


def import_responses(path, plan):
    """Keep raw strings, including invalid forecasts. Reject broken or incomplete runs."""
    answers = {}
    with Path(path).open(encoding="utf-8") as source:
        for n, line in enumerate(source, 1):
            try:
                row = json.loads(line, object_pairs_hook=_unique)
            except (ValueError, RecursionError):
                raise ValueError(f"Malformed JSON record at line {n}") from None
            if (not isinstance(row, dict) or set(row) != {"hash", "text"}
                    or not all(isinstance(v, str) for v in row.values())):
                raise ValueError(f"Expected only hash and text strings at line {n}")
            key = row["hash"]
            if key not in plan or key in answers:
                raise ValueError(f"Unexpected or duplicate hash at line {n}")
            answers[key] = row["text"]
    if len(answers) != len(plan):
        raise ValueError(f"Missing {len(plan) - len(answers)} expected responses")
    return answers


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("export", "import"))
    cli.add_argument("task", choices=study_cases.TASKS)
    cli.add_argument("source", type=Path, help="Original local dataset file or CEI directory")
    cli.add_argument("--folder", type=Path, default=Path("private"), help="Private exchange directory")
    cli.add_argument("--responses", type=Path, help="Import a different response file")
    args = cli.parse_args(argv)
    if args.action == "export" and args.responses:
        cli.error("--responses is for imports only")
    try:
        plan, size = build_plan(args.task, args.source)
        if args.action == "export":
            path = args.folder / f"{args.task}.prompts.jsonl"
            export_prompts(path, plan)
            print(f"Wrote {len(plan)} unique prompts to {path}")
        else:
            path = args.responses or args.folder / f"{args.task}.responses.jsonl"
            answers = import_responses(path, plan)
            invalid = sum(forecast_task.parse(t, size) is None for t in answers.values())
            print(f"Verified {len(answers)} unique responses. {invalid} invalid forecasts retained.")
    except (OSError, ValueError) as error:
        cli.error(str(error))


if __name__ == "__main__":
    main()
