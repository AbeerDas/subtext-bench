"""Frozen controls for the full-view CEI v2 retest. No networking or stored data."""
from collections import defaultdict
import json

from external import _unique
from forecast_task import parse, prompt
from study_cases import EMOTIONS, stamp

SHORT = ("repeat", "rotate", "named")
ARMS = ("cei", "listener", "guide", *SHORT)
GUIDE = ("These readers are trained annotators taking a general American English perspective. "
         "They judge the speaker's strongest emotion from the situation, the roles and the utterance. "
         "If two emotions seem equally strong, they choose the more negative one. "
         "Anger includes frustration, anticipation includes expectation, disgust includes disapproval, "
         "fear includes anxiety, joy includes amusement, sadness includes disappointment, "
         "surprise includes confusion, and trust includes acceptance. ")


def rotations(rows):
    """28 cases per group. Every non-identity cyclic shift appears four times."""
    groups = defaultdict(list)
    for row in rows:
        groups[row.group].append(row)
    shifts = {}
    for group in groups.values():
        if len(group) < 28:
            raise ValueError("Need 28 or more per subtype")
        for j, row in enumerate(sorted(group, key=lambda r: stamp(["controls-v1", r.key]))[:28]):
            shifts[row.key] = j % 7 + 1
    return shifts


def control_prompt(row, arm, shift=0):
    if arm not in ARMS or row.options != EMOTIONS:
        raise ValueError("Unknown variant or labels")
    text = prompt("cei", row, "full")
    head, body = text.split("\n\n", 1)
    order = ", ".join(EMOTIONS)
    if arm == "listener":
        head = head.replace("to the speaker?", "to the listener?")
    if arm == "guide":
        head = head.replace("Treat the quoted", GUIDE + "Treat the quoted")
    if arm == "rotate":
        if shift not in range(1, 8):
            raise ValueError("Missing shift")
        head = head.replace(order, ", ".join(EMOTIONS[shift:] + EMOTIONS[:shift]))
    if arm == "named":
        head = (head.split("Return only")[0] + "Return only a JSON object with these exact keys in "
                "this order: " + order + ". Give each key a nonnegative integer value. "
                "Begin with { and end with }. No Markdown, code fences, or explanation. "
                "Check that the sum is 100.")
    return head + "\n\n" + body


def design(rows, arm):
    if arm not in ARMS:
        raise ValueError("Unknown arm")
    shifts = rotations(rows) if arm in SHORT else {}
    for row in rows:
        if arm in SHORT and row.key not in shifts:
            continue
        shift = shifts[row.key] if arm == "rotate" else 0
        yield row, control_prompt(row, arm, shift), shift


def arm_plan(rows, arm):
    pairs = [(stamp(text), text) for _, text, _ in design(rows, arm)]
    if len(dict(pairs)) != len(pairs):
        raise ValueError("Duplicate full prompt")
    return dict(sorted(pairs))


def decode(arm, text, shift=0):
    if arm not in ARMS or not 0 <= shift < 8 or (shift and arm != "rotate"):
        raise ValueError("Unknown arm or shift")
    if arm == "named":
        try:
            obj = json.loads(text, object_pairs_hook=_unique)
        except (ValueError, TypeError, RecursionError):
            return None
        if type(obj) != dict or set(obj) != set(EMOTIONS):
            return None
        text = json.dumps([obj[k] for k in EMOTIONS])
    values = parse(text, 8)
    return values[-shift:] + values[:-shift] if values else None
