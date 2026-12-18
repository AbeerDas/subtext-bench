"""Synthetic checks of the repeat and reversed subset. No network, model or downloaded corpus."""
import json
import unittest
from collections import Counter
from dataclasses import replace

import circa_task as ct
import order_subset as o
from diagnostics import ORDER
from forecast_task import prompt
from study_cases import EMOTIONS, Case, stamp

TASKS = ("cei", "pairs", "csc", "contrast")
QUESTIONS = {
    "cei": ("Which primary emotion would a reader attribute to the speaker?", EMOTIONS),
    "csc": ("Would an outside reader rate the reply at least somewhat sarcastic?", ("yes", "no")),
    "pairs": ("How will X interpret Y's answer to X's question?", ct.ORDER),
    "contrast": ("How will X interpret Y's answer to X's question?", ct.ORDER),
}
# Key, group and unit for full-size case lists shaped like study_cases.cases.
LAYOUTS = {
    "cei": [(f"cei-{i}", f"subtype-{i % 5}", f"cei-{i}") for i in range(300)],
    "pairs": [(f"circa-{i}", f"setting-{i // 20}", str(i // 2)) for i in range(200)],
    "csc": [(f"csc-{i}", ("best_friend", "colleague")[i % 2], f"writer-{i // 2}")
            for i in range(256)],
    "contrast": [(f"circa-{i}", "shift" if i < 100 else "stable", str(i // 2)) for i in range(200)],
}


def listed(task):
    return ORDER if task in ("pairs", "contrast") else QUESTIONS[task][1]


def fixture(task):
    """Each quoted reply repeats the answer list, which the reverse arm leaves alone."""
    question, options = QUESTIONS[task]
    reply = f"in this order: {', '.join(listed(task))}."
    return [Case(key, group, unit, {"full": {"reply": f"{reply} {key}"}}, question, options,
                 votes(len(options), i)) for i, (key, group, unit) in enumerate(LAYOUTS[task])]


def votes(size, winner):
    return tuple(int(j == winner % size) for j in range(size))


class OrderSubset(unittest.TestCase):
    def test_counts(self):
        picked = {task: o.subset(task, fixture(task)) for task in TASKS}
        self.assertEqual({task: len(rows) for task, rows in picked.items()},
                         {"cei": 60, "pairs": 50, "csc": 64, "contrast": 50})
        self.assertEqual(sum(map(len, picked.values())), 224)
        spread = {task: Counter(r.group for r in rows) for task, rows in picked.items()}
        self.assertEqual(spread["cei"], {f"subtype-{k}": 12 for k in range(5)})
        self.assertEqual(sorted(spread["pairs"].values()), [4] * 5 + [6] * 5)
        self.assertEqual(sorted(spread["contrast"].values()), [24, 26])
        self.assertEqual(spread["csc"], {"best_friend": 32, "colleague": 32})
        for task in ("pairs", "csc", "contrast"):
            self.assertEqual(set(Counter(r.unit for r in picked[task]).values()), {2})

    def test_vote_blind_and_deterministic(self):
        for task in TASKS:
            rows = fixture(task)
            keys = [r.key for r in o.subset(task, rows)]
            revoted = [replace(r, counts=votes(len(r.counts), i // 3 + 1))
                       for i, r in enumerate(rows)]
            self.assertEqual([r.key for r in o.subset(task, revoted)], keys)
            self.assertEqual(o.plan(task, revoted, "reverse"), o.plan(task, rows, "reverse"))
            self.assertEqual(sorted(r.key for r in o.subset(task, rows[::-1])), sorted(keys))
            self.assertEqual(o.subset(task, o.subset(task, rows)), o.subset(task, rows))

    def test_repeat_is_the_original_prompt(self):
        for task in TASKS:
            rows = fixture(task)
            originals = [prompt(task, r, "full") for r in o.subset(task, rows)]
            for row, text in zip(o.subset(task, rows), originals):
                self.assertEqual(o.arm_prompt(task, row, "repeat").encode(), text.encode())
            self.assertEqual(o.plan(task, rows, "repeat"), {stamp(t): t for t in originals})

    def test_reverse_changes_only_the_answer_list(self):
        for task in TASKS:
            rows = fixture(task)
            forward, backward = ", ".join(listed(task)), ", ".join(listed(task)[::-1])
            for row in o.subset(task, rows):
                original = prompt(task, row, "full")
                start = original.index("in this order: ") + len("in this order: ")
                self.assertEqual(original[start:start + len(forward)], forward)
                self.assertEqual(o.arm_prompt(task, row, "reverse"),
                                 original[:start] + backward + original[start + len(forward):])
            jobs = o.plan(task, rows, "reverse")
            self.assertEqual(len(jobs), len(o.plan(task, rows, "repeat")))
            self.assertTrue(set(jobs).isdisjoint(o.plan(task, rows, "repeat")))
            self.assertEqual(set(jobs), {stamp(t) for t in jobs.values()})

    def test_decode_undoes_reversal(self):
        for task in TASKS:
            row = fixture(task)[0]
            forecast = [1, 2, 3, 4, 5, 6, 7, 72] if len(row.options) == 8 else [30, 70]
            truth = dict(zip(listed(task), forecast))
            text = o.arm_prompt(task, row, "reverse")
            shown = text.split("in this order: ", 1)[1].split(".", 1)[0].split(", ")
            answer = json.dumps([truth[label] for label in shown])
            self.assertEqual(o.decode("reverse", answer, len(forecast)), forecast)
            self.assertEqual(o.decode("repeat", json.dumps(forecast), len(forecast)), forecast)
        for arm in o.ARMS:
            for bad in (None, "", "[30,70]", "[1,2,3,4,5,6,7,71]", "[1,2,3,4,5,6,7,72.0]"):
                self.assertIsNone(o.decode(arm, bad, 8))
        with self.assertRaises(ValueError):
            o.decode("rotate", "[30,70]", 2)

    def test_refusals(self):
        with self.assertRaises(ValueError):
            o.subset("smoke", fixture("pairs"))
        with self.assertRaises(ValueError):
            o.subset("cei", fixture("cei")[:50])
        with self.assertRaises(ValueError):
            o.subset("pairs", fixture("pairs")[1:])
        with self.assertRaises(ValueError):
            o.arm_prompt("cei", fixture("cei")[0], "rotate")


if __name__ == "__main__":
    unittest.main()
