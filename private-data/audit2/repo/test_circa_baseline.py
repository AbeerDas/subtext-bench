"""Synthetic checks for the four Circa baselines. No external data needed."""
import csv
import io
import unittest
from contextlib import redirect_stdout
from dataclasses import replace

import circa_baseline as cb
from public_circa import COLUMNS


def examples():
    source = io.StringIO()
    writer = csv.writer(source, delimiter="\t")
    writer.writerow(COLUMNS)
    for i, (topic, question, answer, labels) in enumerate([
        ("t1", "Sun?", "warm", ["yes"] * 4),
        ("t1", "rain", "cold", ["no"] * 5),
        ("t2", "Snow?", "cold", ["no"] * 4 + ["yes"]),
        ("t2", "Heat?", "warm", ["yes"] * 5),
    ]):
        writer.writerow([i, topic, question, "", answer, "#".join(labels), "", ""])
    source.seek(0)
    return cb.load(source)


class BaselineTests(unittest.TestCase):
    def test_scores(self):
        self.assertAlmostEqual(cb.brier([.2, .6, .2], [1, 3, 1]), .56)
        self.assertEqual(cb.brier([0, 1], [4, 0]), 2)
        self.assertEqual(cb.brier([1, 0], [4, 0]), 0)

    def test_question_block(self):
        rows = examples()
        for update in (dict(question=cb.tokenize(" SUN!! ")), dict(canonical=("sun",))):
            rows[2] = replace(rows[2], **update)
            train, test = next(cb.folds(rows))
            self.assertEqual(test, rows[:2])
            self.assertEqual(train, [rows[3]])
        with self.assertRaises(ValueError):
            list(cb.folds(rows[:2]))

    def test_train_only(self):
        train, test = examples()[:2], examples()[2:]
        pred = list(cb.predict(train, test))
        # Equal mass per training pair even when the pairs have unequal vote counts.
        prior, question, answer, both = pred[0]
        self.assertAlmostEqual(prior[0], 2 / (2 + cb.N))
        self.assertEqual(prior, question)  # Unseen question terms contribute nothing.
        self.assertEqual(answer, both)
        self.assertGreater(answer[1], answer[0])
        self.assertAlmostEqual(sum(both), 1)
        changed = [replace(r, counts=r.counts[::-1]) for r in test]
        self.assertEqual(pred, list(cb.predict(train, changed)))

    def test_weighting(self):
        r = cb.evaluate(examples())
        self.assertEqual(len(r), 2)
        self.assertEqual(sum(x["test"] for x in r), 4)
        self.assertEqual(sum(x["votes"] for x in r), 19)
        self.assertEqual(sum(x["excluded"] for x in r), 0)
        scores = cb.aggregate(r)
        for m in cb.METHODS:
            self.assertAlmostEqual(scores["by_vote"][m],
                                   (9 * r[0]["by_vote"][m] + 10 * r[1]["by_vote"][m]) / 19)
            self.assertAlmostEqual(scores["by_pair"][m],
                                   (r[0]["by_pair"][m] + r[1]["by_pair"][m]) / 2)
        output = io.StringIO()
        with redirect_stdout(output):
            cb.display(r)
        self.assertIn("by_vote", output.getvalue())
        self.assertNotIn("warm", output.getvalue())


if __name__ == "__main__":
    unittest.main()
