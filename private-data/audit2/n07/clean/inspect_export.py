"""Extract one local Subtext generation log. Never runs a model or a scorer."""
import argparse
import json
import os
from pathlib import Path

from pilot import AXES


def unique_keys(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return obj


def parse_forecast(text):
    """Reject malformed answers without fixing, rounding or reordering counts."""
    if not isinstance(text, str):
        return None
    try:
        obj = json.loads(text, object_pairs_hook=unique_keys)
    except (ValueError, RecursionError):
        return None
    if not isinstance(obj, dict) or set(obj) != set(AXES):
        return None
    for key, labels in AXES.items():
        counts = obj[key]
        if (not isinstance(counts, list) or len(counts) != len(labels)
                or any(type(n) is not int or n < 0 for n in counts)
                or sum(counts) != 100):
            return None
    return obj


def export_rows(header, samples):
    """Keep failed predictions as null. Reject ambiguous runs before writing."""
    task_name = header.eval.task
    model = header.eval.model
    if header.status != "success" or task_name not in ("read_subtext", "reply_to_sam"):
        raise ValueError("Expected one successful Subtext generation log")
    if not isinstance(model, str) or not model.strip():
        raise ValueError("Missing model ID")
    rows = {}
    for sample in samples:
        cid = str(sample.id)
        if sample.epoch != 1 or not cid.strip() or cid in rows:
            raise ValueError("Expected one epoch and one sample per unique case ID")
        text = None if sample.error else sample.output.completion
        if task_name == "read_subtext":
            payload = {"forecast": parse_forecast(text)}
        else:
            payload = {"reply": text if text and text.strip() else None}
        rows[cid] = dict(model=model, case_id=cid, **payload)
    if not rows or (header.results is not None and len(rows) != header.results.total_samples):
        raise ValueError("Missing or incomplete sample records")
    return [rows[key] for key in sorted(rows)]


def export(log_path, destination):
    from inspect_ai.log import read_eval_log, read_eval_log_samples

    if log_path.suffix != ".eval" or not log_path.is_file():
        raise ValueError("Choose one local .eval file")
    if destination.suffix != ".jsonl":
        raise ValueError("Choose a new .jsonl output path")
    header = read_eval_log(log_path, header_only=True)
    rows = export_rows(header, read_eval_log_samples(log_path))
    destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    # Exclusive creation keeps prior runs intact. Restrict output to the owner.
    fd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row) + "\n")
    key = "forecast" if "forecast" in rows[0] else "reply"
    missing = sum(row[key] is None for row in rows)
    print(f"Exported {len(rows)} {key} rows, {missing} null. Check errors in the private log.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path, help="One successful, single-epoch .eval log")
    parser.add_argument("--out", required=True, type=Path, help="New private JSONL file")
    args = parser.parse_args()
    try:
        export(args.log, args.out)
    except ModuleNotFoundError as error:
        if error.name != "inspect_ai":
            raise
        parser.error("Install inspect-ai from requirements.txt first")
    except (OSError, ValueError) as error:
        parser.error(str(error))
