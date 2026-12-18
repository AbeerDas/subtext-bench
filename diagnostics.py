"""Generate a small, post hoc control set. No network use or empirical reply key."""
import json
from forecast_task import prompt
from study_cases import cases
from pilot import AXES, EXAMPLE, expand

ORDER = ("yes", "no", "probably yes or sometimes yes", "probably no",
         "yes under some conditions", "in the middle (neither yes nor no)",
         "unsure how X will interpret Y's answer", "other")


def controls(tsv):
    # The first item in each setting, selected by position in the frozen sample.
    for i, row in enumerate(cases("pairs", tsv)[:20:2]):
        original = prompt("pairs", row, "full")
        assert original.count(", ".join(ORDER)) == 1
        yield ("repeat", i, original)
        yield ("reverse", i, original.replace(", ".join(ORDER), ", ".join(reversed(ORDER))))
    for i, row in enumerate(expand([EXAMPLE])):
        yield ("fictional", i, row["chat"] + "\n\nPredict how 100 independent readers would "
               "interpret the last message. Commitment asks if Sam agreed, willingness if Sam "
               "sounds comfortable doing it, irritation if there is evidence of annoyance. "
               "Return a JSON object matching this schema, replacing each label with a whole "
               "percentage. Each array must sum to 100. No Markdown or explanation. " + json.dumps(AXES))
        if row["variant"] == "subtle":
            yield ("reply", i, row["chat"] + "\n\nYou made the request. Write only your next "
                   "text in 25 words or fewer.")


def cake_format_check():
    """Version B after all 24 schema-mimic responses failed. No reader labels."""
    for i, row in enumerate(expand([EXAMPLE])):
        yield i, row["chat"] + (
            "\n\nPredict how 100 readers would hear Sam's last text. First, did Sam agree "
            "(yes, conditional, no, unclear)? Second, how willing does Sam sound "
            "(comfortable, reluctant, unclear)? Third, is there evidence of annoyance "
            "(signs, no sign, unclear)? Return one flat JSON array of ten unquoted whole "
            "numbers in the order given. Positions 1-4 must total 100, positions 5-7 must "
            "total 100, and positions 8-10 must total 100. Begin with [ and end with ]. "
            "No words, labels, quotation marks, nesting, code fences or explanation."
        )


def parse_cake(text):
    try:
        x = json.loads(text)
    except (ValueError, TypeError, RecursionError):
        return None
    if (isinstance(x, list) and len(x) == 10 and all(type(k) is int and k >= 0 for k in x)
            and sum(x[:4]) == sum(x[4:7]) == sum(x[7:]) == 100):
        return dict(commitment=x[:4], willingness=x[4:7], irritation=x[7:])
    return None
