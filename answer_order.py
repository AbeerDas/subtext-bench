"""Balanced answer orders. Each unit (a Circa pair, challenge pair, CEI scenario or CSC writer) gets one
order of the answer list, either a rotation or a reversed rotation, spread evenly within its setting,
subtype or challenge group and chosen by hash of row keys only. The order is undone before scoring."""
from collections import defaultdict

import circa_task as ct
from diagnostics import ORDER as CIRCA_OPTIONS
from forecast_task import parse, prompt
from study_cases import stamp

VERSION = "answer-order-v1"


def orders(n):
    """The n rotations of the list, each also read backwards, without repeats. 16 for eight labels."""
    found = []
    for shift in range(n):
        rotation = tuple((shift + i) % n for i in range(n))
        for order in (rotation, rotation[::-1]):
            if order not in found:
                found.append(order)
    return found


def listed_options(task, row):
    return CIRCA_OPTIONS if task in (*ct.SPLITS, "contrast") else row.options


def assign(task, rows):
    """Map each row key to the order its unit shows. Both rows of a pair share one order. Votes are never read."""
    units, unit_groups = defaultdict(list), defaultdict(set)
    for row in rows:
        units[row.unit].append(row.key)
        unit_groups[row.unit].add(row.group)
    strata = defaultdict(list)
    for unit, keys in units.items():
        strata[tuple(sorted(unit_groups[unit]))].append(sorted(keys))
    choices = orders(len(rows[0].options))
    result = {}
    for stratum, members in strata.items():
        start = int(stamp([VERSION, task, stratum, "start"]), 16) % len(choices)
        for i, keys in enumerate(sorted(members, key=lambda k: stamp([VERSION, task, k]))):
            for key in keys:
                result[key] = choices[(start + i) % len(choices)]
    return result


def ordered_prompt(task, row, view, order):
    """The version 2 prompt with only the instruction's answer list shown in the given order."""
    listed = listed_options(task, row)
    if sorted(order) != list(range(len(listed))):
        raise ValueError("Expected a permutation of the answer list")
    text = prompt(task, row, view)
    forward = f"in this order: {', '.join(listed)}."
    shown = f"in this order: {', '.join(listed[i] for i in order)}."
    instruction, data = text.split("\n\n", 1)
    if instruction.count(forward) != 1:
        raise ValueError("Expected the answer list once in the instruction")
    return instruction.replace(forward, shown) + "\n\n" + data


def decode(text, order):
    """Parse strictly, then put each number back on the label it was listed against."""
    values = parse(text, len(order))
    if values is None:
        return None
    canonical = [0] * len(order)
    for position, label in enumerate(order):
        canonical[label] = values[position]
    return canonical
