"""Synthetic checks for vote partition, matching, overlap, secrecy and stability."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import contrast as c


def record(cid, answer, context="park", q=None, canonical=""):
    return {"id": str(cid), "context": context, "answer-Y": answer,
            "question-X": q or f"question {cid}", "canquestion-X": canonical}


def panel(cid, polarity, held=("Other", "Unsure", "Conditional yes")):
    values = [None] * 5
    for j, vote in zip(c.vote_order(str(cid)), [polarity, polarity, *held]):
        values[j] = vote
    return values


def fixture():
    rows = [record(i, text) for i, text in enumerate(
        ("can do", "can do", "maybe", "maybe", "all good", "all good"))]
    votes = [panel(i, label) for i, label in enumerate(("Yes", "No", "No", "No", "Yes", "Yes"))]
    return rows, votes


class ScreenOnly:
    def __init__(self, cid, votes):
        self.allowed = {k: votes[k] for k in c.vote_order(cid)[:2]}

    def __len__(self):
        return 5

    def __getitem__(self, key):
        if key not in self.allowed:
            raise AssertionError("Selection read a held-out vote")
        return self.allowed[key]


class ContrastTest(unittest.TestCase):
    def test_vote_split(self):
        rows, votes = fixture()
        masked = [ScreenOnly(r["id"], v) for r, v in zip(rows, votes)]
        pairs = c.select(rows, masked, set())
        self.assertEqual(pairs, [("shift", 0, 1), ("stable", 4, 5)])
        cases = c.materialize(rows, votes, pairs)
        self.assertEqual([r.unit for r in cases], ["0", "0", "1", "1"])
        for row in cases:
            self.assertEqual(row.counts, (0, 0, 0, 0, 1, 0, 1, 1))
            self.assertEqual(set(row.views), {"full"})
            self.assertEqual(set(row.views["full"]), {"context", "X", "Y"})
        changed = [panel(i, v[c.vote_order(str(i))[0]], ("No",)*3) for i, v in enumerate(votes)]
        self.assertEqual(c.select(rows, changed, set()), pairs)
        revised = c.materialize(rows, changed, pairs)
        self.assertEqual(c.id_digest(cases), c.id_digest(revised))
        self.assertTrue(all(row.counts[1] == 3 for row in revised))

    def test_order_independence(self):
        rows, votes = fixture()
        def ids(rows, votes):
            return c.id_digest(c.materialize(rows, votes, c.select(rows, votes, set())))
        self.assertEqual(ids(rows, votes), ids(rows[::-1], votes[::-1]))
        self.assertEqual(c.vote_order(" 34 "), c.vote_order("34"))

    def test_every_shift_matched_in_setting(self):
        rows, votes = fixture()
        for r in rows[4:]:
            r["context"] = "forest"
        self.assertEqual(c.select(rows, votes, set())[1], ("stable", 2, 3))
        rows[2]["context"] = "forest"
        with self.assertRaisesRegex(ValueError, "Missing same-setting"):
            c.select(rows, votes, set())

    def test_exclude_questions_transitively_and_answers_globally(self):
        rows, votes = fixture()
        rows += [record("x", "spare", q="from before", canonical="bridge"),
                 record("y", "spare 2", q="Bridge!", canonical="QUESTION 4"),
                 record("z", "MAYBE!", context="forest")]
        votes += [panel(k, "Yes") for k in "xyz"]
        self.assertEqual(c.select(rows, votes, {"x"})[1], ("stable", 2, 3))
        with self.assertRaisesRegex(ValueError, "Missing same-setting"):
            c.select(rows, votes, {"x", "z"})
        rows[1]["canquestion-X"] = rows[0]["question-X"]
        with self.assertRaisesRegex(ValueError, "No eligible"):
            c.select(rows, votes, set())

    def test_only_two_agreeing_yes_or_no_votes_select(self):
        self.assertIsNone(c.screen("2", ["Yes"] * 4))
        self.assertIsNone(c.screen("2", ["Probably no"] * 5))
        values = panel("2", "Yes")
        values[c.vote_order("2")[0]] = "No"
        self.assertIsNone(c.screen("2", values))

    def test_identifiers_and_source_guard(self):
        rows, votes = fixture()
        for bad_rows, excluded in [(rows, {"missing"}), (rows[:-1]+[rows[0]], set())]:
            with self.assertRaises(ValueError):
                c.select(bad_rows, votes, excluded)
        with TemporaryDirectory() as d:
            f = Path(d) / "synthetic.tsv"
            f.write_text("example")
            with self.assertRaisesRegex(ValueError, "digest"):
                c.contrast_cases(f)


if __name__ == "__main__":
    unittest.main()
