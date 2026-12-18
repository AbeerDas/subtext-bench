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
