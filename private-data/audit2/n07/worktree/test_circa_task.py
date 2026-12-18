"""Synthetic data exercises the public Circa pipeline without using an API."""
import importlib.util
import io
import json
import unittest
from collections import Counter
from unittest.mock import patch

import circa_task as ct
from public_circa import COLUMNS


def fixture(reverse=False, votes="Yes#No#Yes#Yes", situations=10):
    rows = []
    for context in range(situations):
        for question, size in (("Try?", 10), ("Try again?", 10), ("Short?", 9)):
            for i in range(size):
                cells = [f"hidden-ID-{len(rows)}", str(context), question, "hidden-canonical",
                         f"Response {i}", votes, "hidden-gold", "hidden-relaxed"]
                rows.append("\t".join(cells))
    if reverse:
        rows.reverse()
    return io.StringIO("\n".join(["\t".join(COLUMNS), *rows]))


class TestCircaVotes(unittest.TestCase):
    def test_selection(self):
        items = ct.select(fixture())
        self.assertEqual(len(items), 100)
        self.assertEqual(len(set(i.case_id for i in items)), 100)
        self.assertEqual(items, ct.select(fixture(reverse=True)))
        changed = ct.select(fixture(votes="No#No#No#No#No"))
        self.assertEqual([x.prompt for x in items], [x.prompt for x in changed])
        self.assertEqual([x.case_id for x in items], [x.case_id for x in changed])
        groups = Counter()
        for item in items:
            self.assertNotIn("hidden-", item.prompt)
            self.assertNotIn("Yes#No", item.prompt)
            body = json.loads(item.prompt.split("\n\n", 1)[1])
            self.assertEqual(set(body), {"context", "X", "Y"})
            self.assertNotEqual(body["X"], "Short?")
            self.assertEqual(item.counts, (3, 1, 0, 0, 0, 0, 0, 0))
            groups[body["context"], body["X"]] += 1
        self.assertEqual(sorted(groups.values()), [10] * 10)
        with self.assertRaises(ValueError):
            ct.select(fixture(situations=9))

    def test_parser_and_categories(self):
        self.assertEqual(ct.ORDER, ("Yes", "No", "Probably yes / sometimes yes", "Probably no",
                                    "Conditional yes", "In the middle", "Unsure", "Other"))
        good = [75, 25] + [0] * 6
        self.assertEqual(ct.parse(json.dumps(good)), good)
        for answer in ("", None, "{}", json.dumps(good) + " done", "[100]",
                       "[0.0,0,0,0,0,0,0,100]", "[true,99,0,0,0,0,0,0]",
                       "[-1,101,0,0,0,0,0,0]", "[1,2,3,4,5,6,7,8]"):
            self.assertIsNone(ct.parse(answer))

    def test_brier(self):
        yes = [100] + [0] * 7
        self.assertEqual(ct.loss(yes, [4] + [0] * 7), 0)
        self.assertEqual(ct.loss(yes, [0, 5] + [0] * 6), 2)
        self.assertAlmostEqual(ct.loss(yes, [3, 1] + [0] * 6), 0.5)
        self.assertAlmostEqual(ct.loss(yes, [4, 1] + [0] * 6), 0.4)
        with self.assertRaises(ValueError):
            ct.loss(yes, [3] + [0] * 7)

    def test_predictions(self):
        items = ct.select(fixture())
        data = "\n".join(json.dumps({"case_id": i.case_id, "forecast": [100] + [0] * 7})
                         for i in items)
        pred = ct.read_predictions(io.StringIO(data))
        pred[items[0].case_id] = None
        results = ct.summarize(items, pred)
        self.assertEqual(results, {"invalid": 1, "valid_only": 0.5, "penalized": 0.515})
        pred.pop(items[1].case_id)
        with self.assertRaises(ValueError):
            ct.summarize(items, pred)
        with self.assertRaises(ValueError):
            ct.read_predictions(io.StringIO(data + "\n" + data))
        with self.assertRaises(ValueError):
            ct.read_predictions(io.StringIO('{"case_id":"a","case_id":"a","forecast":null}'))

    @unittest.skipUnless(importlib.util.find_spec("inspect_ai"), "Optional Inspect package absent")
    def test_inspect_contract(self):
        items = ct.select(fixture())
        with patch.object(ct, "load_items", return_value=items):
            task = ct.circa_votes(tsv="synthetic.tsv")
        self.assertEqual(len(task.dataset), 100)
        self.assertEqual(task.dataset[0].input, items[0].prompt)
        self.assertEqual(json.loads(task.dataset[0].target), list(items[0].counts))


if __name__ == "__main__":
    unittest.main()
