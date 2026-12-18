"""Offline reply review checks using only fictional messages."""
import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from pilot import EXAMPLE, assign
from review import KEY, SHEETS, prepare, summarize


class ReviewTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.cases, self.replies, self.out = root / "cases.json", root / "replies.jsonl", root / "review"
        rows, _ = assign([dict(EXAMPLE, welcome=" =2+2")])
        self.cases.write_text(json.dumps(rows))
        self.answers = [dict(model="hidden-name", case_id=r["case_id"], reply="ok")
                        for r in rows if r["variant"] == "subtle"]
        self.plain = next(r["case_id"] for r in rows if r["variant"] == "plain")

    def prepare(self, models=()):
        self.replies.write_text("\n".join(map(json.dumps, self.answers)))
        return prepare(self.cases, self.replies, self.out, models)

    def read(self, name):
        with (self.out / name).open(newline="", encoding="utf-8") as file:
            return list(csv.reader(file))

    def write(self, name, rows):
        with (self.out / name).open("w", newline="", encoding="utf-8") as file:
            csv.writer(file).writerows(rows)

    def test_blind_export(self):
        self.answers[0]["reply"] = '\t＠hint,"ok"\nnext'
        self.answers.append(dict(model="hidden-name", case_id=self.plain, reply="plain-only"))
        self.prepare()
        self.assertTrue((self.out / KEY).is_file())
        ids = set()
        for name in SHEETS:
            rows = self.read(name)
            self.assertEqual(len(rows), 4)
            self.assertNotIn(self.answers[0]["case_id"], [v for r in rows for v in r])
            for forbidden in ("hidden-name", "plain-only"):
                self.assertNotIn(forbidden, str(rows))
            self.assertTrue(any(r[1].startswith("' =") and r[2].startswith("'\t＠") for r in rows))
            ids.update(r[0] for r in rows[1:])
        self.assertEqual(len(ids), 9)
        with self.assertRaises(FileExistsError):
            self.prepare()

    def test_coverage(self):
        a, b, c = self.answers
        a["reply"], b["reply"] = "word " * 26, None
        self.answers.pop()
        result = self.prepare(["hidden-name", "absent"])
        self.assertEqual(result["hidden-name"]["missing"], [b["case_id"], c["case_id"]])
        self.assertEqual(result["hidden-name"]["overlength"], [a["case_id"]])
        self.assertEqual(len(result["absent"]["missing"]), 3)
        self.assertEqual(self.read(SHEETS[0])[1][2], a["reply"])
        self.assertIsNone(summarize(self.out)["absent"]["means"]["fit"])

    def test_matched_report(self):
        self.answers.append(dict(self.answers[0], model="second"))
        self.prepare()
        for name in SHEETS:
            rows = self.read(name)
            for row in rows[1:]:
                row[3:] = ["1", "2", "0", "0"]
            self.write(name, rows)
        summary = summarize(self.out)
        self.assertEqual(summary["hidden-name"]["complete_replies"], 3)
        for result in summary.values():
            self.assertEqual(result["matched_replies"], 1)
            self.assertEqual(result["matched_means"]["fit"], 1)

    def test_scores(self):
        self.prepare()
        for i, name in enumerate(SHEETS):
            rows = self.read(name)
            for row in rows[1:]:
                row[3:] = [i, 2, 1, int(i == 2)]
            if i == 0:
                rows[1][3:] = [""] * 4
            self.write(name, rows)
        result = summarize(self.out)["hidden-name"]
        self.assertEqual((result["complete_replies"], result["skipped_reviews"]), (2, 1))
        self.assertEqual(result["means"]["fit"], 1)
        self.assertAlmostEqual(result["means"]["unsupported_accusation"], 1 / 3)
        self.assertEqual(result["unanimous_fraction"]["fit"], 0)
        self.assertEqual(result["unanimous_fraction"]["respect"], 1)

    def test_cli(self):
        self.replies.write_text(json.dumps(self.answers[0]))
        script = str(Path(__file__).with_name("review.py"))
        for args in [["prepare", "--cases", self.cases, "--replies", self.replies, "--out", self.out],
                     ["summarize", "--dir", self.out]]:
            output = subprocess.check_output([sys.executable, "-B", script, *args], text=True)
            self.assertEqual(len(json.loads(output)["hidden-name"]["missing"]), 2)

    def test_bad_inputs(self):
        for bad in [self.answers[0], dict(self.answers[0], case_id="unknown"),
                    dict(self.answers[0], model="unexpected")]:
            self.answers.append(bad)
            with self.assertRaises(ValueError):
                self.prepare(["hidden-name"])
            self.answers.pop()

    def test_reject_malformed_returns(self):
        self.prepare()
        name = SHEETS[0]
        rows = self.read(name)
        for invalid in [rows[:-1], rows + [rows[1]], [rows[0], *self.read(SHEETS[1])[1:]]]:
            self.write(name, invalid)
            with self.assertRaises(ValueError):
                summarize(self.out)
        for index, value in [(1, "edited"), (3, "2"), (4, "3"), (6, "2")]:
            row = rows[1].copy()
            row[index] = value
            self.write(name, [rows[0], row, *rows[2:]])
            with self.assertRaises(ValueError):
                summarize(self.out)


if __name__ == "__main__":
    unittest.main()
