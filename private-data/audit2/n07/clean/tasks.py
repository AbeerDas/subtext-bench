"""Inspect tasks. The default is one fictional example. See docs/inspect-export.md."""
import json
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.solver import generate

from inspect_export import unique_keys
from pilot import AXES, EXAMPLE, expand

PROMPT_VERSION = "1.0.0"
READ = (
    "How would 100 independent readers of English text messages interpret "
    "the last message? Predict votes for commitment (did the sender agree "
    "to the request?), willingness (do they sound comfortable doing it?) "
    "and irritation (is there evidence of annoyance?). Use only the chat. "
    "Return only a JSON object. Replace the labels below with nonnegative "
    "integer counts in the same order. Each array must sum to 100. "
    + json.dumps(AXES)
)
RESPOND = (
    "You made the request in the chat. Write just your next text to the "
    "person who answered in 25 words or fewer."
)


def _reviewed_rows(path):
    source = Path(path)
    if source.suffix != ".jsonl" or not source.is_file():
        raise ValueError("Use a local, reviewed model-input JSONL file")
    seen = set()
    with source.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            try:
                row = json.loads(line, object_pairs_hook=unique_keys)
            except (ValueError, RecursionError):
                raise ValueError(f"Invalid JSON at line {line_no}") from None
            if (not isinstance(row, dict) or set(row) != {"case_id", "chat", "variant"}
                    or not all(isinstance(v, str) and v.strip() for v in row.values())
                    or row["case_id"] != row["case_id"].strip()
                    or row["case_id"] in seen or row["variant"] not in ("subtle", "plain")):
                raise ValueError(f"Invalid model-input row or repeated ID at line {line_no}")
            seen.add(row["case_id"])
            yield row


def samples(reply=False, input_path="", allow_reviewed=False):
    """Filter privately by variant. Only the chat and task instruction go to the model."""
    if input_path:
        if allow_reviewed is not True:
            raise ValueError("Reviewed data requires -T allow_reviewed=true")
        rows = _reviewed_rows(input_path)
    else:
        if allow_reviewed:
            raise ValueError("Provide -T input_path=... with allow_reviewed")
        rows = (dict(row, case_id=i) for i, row in enumerate(expand([EXAMPLE]), 1))

    items = [
        Sample(id=row["case_id"], input=row["chat"] + "\n\n" + (RESPOND if reply else READ))
        for row in rows if not reply or row["variant"] == "subtle"
    ]
    if not items:
        raise ValueError("No matching chats in model-input file")
    return items


@task
def read_subtext(input_path: str = "", allow_reviewed: bool = False):
    """Forecast three sets of reader votes for each chat."""
    return Task(dataset=samples(False, input_path, allow_reviewed),
                solver=generate(), version=PROMPT_VERSION)


@task
def reply_to_sam(input_path: str = "", allow_reviewed: bool = False):
    """Request a fresh reply for each subtle chat without showing prior forecasts."""
    return Task(dataset=samples(True, input_path, allow_reviewed),
                solver=generate(), version=PROMPT_VERSION)
