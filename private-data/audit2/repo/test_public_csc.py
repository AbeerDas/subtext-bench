"""Fictional rating panels only. No external data required."""
import csv
import io
import unittest
from contextlib import redirect_stdout

from public_csc import FIELDS, analyze, report


def group(writer, context_id, role, context, reply, score, ratings):
    return [[writer, context_id, writer + str(i), role, context, reply, score, rating]
            for i, rating in enumerate(ratings)]


def run(rows):
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(FIELDS)
    writer.writerows(rows)
    stream.seek(0)
    return analyze(stream)


class TestCSC(unittest.TestCase):
    def setUp(self):
        self.rows = (
            group("alpha", "fa", "best_friend", "hidden one", "red", 3, [4, 4, 5, 3])
            + group("alpha", "cb", "colleague", "hidden two", "green", 4, [1, 2, 4, 4])
            + group("beta", "fb", "best_friend", "hidden two", "green", 4, [1, 1, 1, 6])
            + group("beta", "ca", "colleague", "hidden one", "blue", 6, [6, 6, 6, 5]))

    def test_panels(self):
        result = run(self.rows)
        self.assertEqual(result, run(self.rows[::-1]))
        self.assertEqual((result["responses"], result["ratings"], result["evaluators"]), (4, 16, 8))
        friend, colleague = (result["roles"][r] for r in ("best_friend", "colleague"))
        self.assertEqual((friend["writer_high"], friend["evaluator_high"]), (1, 4))
        self.assertEqual((friend["higher"], friend["lower"], friend["opposite"]), (1, 1, 2))
        self.assertEqual((colleague["split"], colleague["opposite"]), (1, 0))
        self.assertEqual(friend["writer_mean"], 3.5)
        self.assertEqual(friend["evaluator_mean"], 25/8)
        self.assertEqual(result["context"]["paired"], 2)
        self.assertEqual(result["writer"]["paired"], 2)
        self.assertEqual(result["context_reply"], 1)
        self.assertEqual(result["writer_context"], 0)
        with redirect_stdout(io.StringIO()) as output:
            report(result)
        for fragment in ("hidden", "alpha", "green", "beta"):
            self.assertNotIn(fragment, output.getvalue())

    def test_unequal_group_sizes(self):
        self.rows += group("alpha", "fc", "best_friend", "elsewhere", "red", 1, [1]*4)
        result = run(self.rows)
        self.assertAlmostEqual(result["pooled_gap"], 2/3)
        self.assertEqual(result["writer"]["opposite_rate"], 0.75)
        self.assertEqual(result["context"]["opposite_rate"], 1)
        self.assertEqual(result["context"]["total"], 3)

    def test_no_shared_units(self):
        result = run(self.rows[:4] + group("beta", "c", "colleague", "other", "ok", 1, [1]*4))
        self.assertEqual(result["writer"], {"total": 2, "paired": 0})
        self.assertEqual(result["context"], {"total": 2, "paired": 0})

    def test_invalid_panels(self):
        for rows in ([], self.rows[:-1], self.rows + self.rows[:1], self.rows[:4]):
            with self.assertRaises(ValueError):
                run(rows)
        for col, val in ((7, 7), (6, 0), (6, 4), (2, "alpha1"), (2, "other"),
                         (3, "unknown"), (5, "different"), (4, "")):
            changed = [r.copy() for r in self.rows]
            changed[0][col] = val
            with self.assertRaises(ValueError):
                run(changed)


if __name__ == "__main__":
    unittest.main()
