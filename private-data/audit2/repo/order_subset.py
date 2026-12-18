"""Vote-blind subset asked twice more, as is and with the answer list reversed. No network use."""
import argparse
from collections import defaultdict
from pathlib import Path

import circa_task as ct
from contrast import id_digest
from diagnostics import ORDER as CIRCA_OPTIONS
from forecast_task import parse, prompt
from study_cases import cases, stamp

VERSION = "order-subset-v1"
ARMS = ("repeat", "reverse")
# Units asked again per task. A unit is a CEI scenario, Circa pair, CSC writer or challenge pair.
SUBSET_UNITS = {"cei": 60, "pairs": 25, "csc": 32, "contrast": 25}
ROWS_PER_UNIT = {"cei": 1, "pairs": 2, "csc": 2, "contrast": 2}


def subset(task, rows):
    """Rank whole units by a hash of their row keys within each subtype, setting or challenge group,
    and take an even share of each. Votes are never read."""
    if task not in SUBSET_UNITS:
        raise ValueError("Unknown task")
    units = defaultdict(list)
    for row in rows:
        units[row.unit].append(row)
    strata = defaultdict(list)
    for members in units.values():
        if len(members) != ROWS_PER_UNIT[task]:
            raise ValueError("Expected every row of each unit")
        # Each CSC writer has a best friend and a colleague reply, so all writers share one stratum.
        strata[tuple(sorted({r.group for r in members}))].append(sorted(r.key for r in members))
    base, extra = divmod(SUBSET_UNITS[task], len(strata))
    chosen = set()
    for rank, stratum in enumerate(sorted(strata, key=lambda s: stamp([VERSION, task, s]))):
        quota = base + (rank < extra)
        ranked = sorted(strata[stratum], key=lambda keys: stamp([VERSION, keys]))
        if len(ranked) < quota:
            raise ValueError("Too few units in a subtype, setting or challenge group")
        for keys in ranked[:quota]:
            chosen.update(keys)
    picked = [row for row in rows if row.key in chosen]
    if len(picked) != SUBSET_UNITS[task] * ROWS_PER_UNIT[task]:
        raise ValueError("Duplicate case key")
    return picked


def arm_prompt(task, row, arm):
    """The full-view prompt unchanged, or with only the instruction's answer list reversed."""
    if arm not in ARMS:
        raise ValueError("Unknown arm")
    text = prompt(task, row, "full")
    if arm == "repeat":
        return text
    listed = CIRCA_OPTIONS if task in (*ct.SPLITS, "contrast") else row.options
    forward, backward = (f"in this order: {', '.join(x)}." for x in (listed, listed[::-1]))
    instruction, data = text.split("\n\n", 1)
    if instruction.count(forward) != 1:
        raise ValueError("Expected the answer list once in the instruction")
    return instruction.replace(forward, backward) + "\n\n" + data


def plan(task, rows, arm):
    """Distinct prompts for one arm on the subset of a task's cases, keyed as forecast_task.plan."""
    inputs = {}
    for row in subset(task, rows):
        text = arm_prompt(task, row, arm)
        inputs.setdefault(stamp(text), text)
    return dict(sorted(inputs.items()))


def decode(arm, text, size):
    """Parse strictly, then put a reversed-arm answer back in the original label order."""
    if arm not in ARMS:
        raise ValueError("Unknown arm")
    values = parse(text, size)
    return values[::-1] if arm == "reverse" and values else values


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("circa", type=Path, help="the pinned circa-data.tsv")
    cli.add_argument("cei", type=Path, help="folder holding the five pinned CEI CSVs")
    cli.add_argument("csc", type=Path, help="the pinned CSC data_part2.csv")
    args = cli.parse_args()
    for task, path in (("cei", args.cei), ("pairs", args.circa), ("csc", args.csc),
                       ("contrast", args.circa)):
        rows = cases(task, path)
        picked = subset(task, rows)
        prompts = ", ".join(f"{len(plan(task, rows, arm))} {arm}" for arm in ARMS)
        print(f"{task}: {len(picked)} rows, prompts {prompts}, ID SHA-256 {id_digest(picked)}")
