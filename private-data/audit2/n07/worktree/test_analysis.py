"""Offline analysis checks. All texts, readers and forecasts are artificial."""
import csv
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from analysis import analyze, interval, loss, read_json
from pilot import EXAMPLE, write_sheets


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        csv.writer(stream).writerows(rows)


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.reader(stream))


def dump(path, rows):
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")


class MatchedStudy(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.dir, self.dyads = root / "sheets", root / "pairs.json"
        self.a, self.b = root / "a.jsonl", root / "b.jsonl"
        with redirect_stdout(io.StringIO()):
            write_sheets([EXAMPLE, dict(EXAMPLE, family="tea", request="jo: can you make tea?",
                                       welcome="=2+2")], self.dir)
        self.dyads.write_text('{"cake":"pair-1","tea":"pair-2"}')
        self.reader = self.dir / "reader-01.csv"
        self.cases = read_json(self.dir / "facilitator-only.json")
        labels = {r["case_id"]: "reluctant" if r["history"] == "competing" else "comfortable"
                  for r in self.cases}
        for path in self.dir.glob("reader-*.csv"):
            rows = read_csv(path)
            for row in rows[1:]:
                row[2:] = ["yes", labels[row[0]], "no_sign"]
            write_csv(path, rows)

        def forecast(cid, perfect):
            reluctant = perfect and labels[cid] == "reluctant"
            return dict(commitment=[100, 0, 0, 0], irritation=[0, 100, 0],
                        willingness=[0, 100, 0] if reluctant else [100, 0, 0])

        self.records = [dict(model="first", case_id=c, forecast=forecast(c, True)) for c in labels]
        dump(self.a, self.records)
        dump(self.b, [dict(model="second", case_id=c, forecast=forecast(c, False)) for c in labels])

    def run_report(self):
        return analyze(self.dir, self.dyads, self.a, self.b)

    def test_worked_scores_and_interval(self):
        self.assertAlmostEqual(loss([20, 60, 20], [1, 3, 1]), 0.56)
        self.assertAlmostEqual(loss([50, 0, 0, 50], [1, 0, 0, 1]), 0.5)
        self.assertEqual(interval([-1, 1]), [-1, 1])
        self.assertIsNone(interval([1]))

    def test_cli_and_diagnostics(self):
        cmd = [sys.executable, "-B", str(Path(__file__).with_name("analysis.py")), "--dir", self.dir,
               "--dyads", self.dyads, "--forecasts", self.a, self.b]
        report = json.loads(subprocess.check_output(cmd, text=True))
        self.assertEqual(report, self.run_report())
        self.assertEqual(report["readers"]["rows"]["complete"], 60)
        self.assertEqual(report["primary"]["n_families"], 2)
        self.assertAlmostEqual(report["primary"]["a_minus_b"], -2/3)
        self.assertEqual(report["primary"]["interval95"], [-2/3, -2/3])
        diag = report["diagnostics"]
        self.assertEqual(diag["n_reluctant"], 4)
        self.assertEqual(diag["always_unclear_loss"], 2)
        self.assertEqual(diag["hedge_rule_loss"], 1)
        self.assertEqual(diag["context_shifts_pp"]["cake"]["plain"]["readers"], 100)
        self.assertEqual(diag["comparisons"]["A"]["short_reused_loss"], 1)
        self.assertEqual(diag["comparisons"]["B"]["missed_reluctance_pct"], 100)
        self.assertEqual(diag["comparisons"]["B"]["mean_absolute_shift_gap_pp"]["subtle"], 100)
        self.assertNotIn("bakery", json.dumps(report))

    def test_forecast_failures(self):
        self.records[0]["forecast"] = None
        self.records[1]["forecast"]["commitment"] = [True, 99, 0, 0]
        self.records[2]["forecast"]["willingness"] = [50, 50]
        self.records[3]["forecast"]["irritation"] = [0, 99, 0]
        dump(self.a, self.records[:4] + self.records[5:])
        report = self.run_report()
        self.assertEqual(len(report["runs"]["A"]["invalid"]), 4)
        self.assertEqual(len(report["runs"]["A"]["missing"]), 1)
        self.assertEqual(report["primary"]["n_families"], 1)
        self.assertIsNone(report["primary"]["interval95"])
        self.assertAlmostEqual(report["penalized_a_minus_b"], 5/6 - 2/3)
        dump(self.a, self.records[:1])
        report = self.run_report()
        self.assertIsNone(report["primary"]["a_minus_b"])
        self.assertEqual(report["runs"]["A"]["penalized_willingness"], 2)

    def test_missing_votes_and_partial_exclusions(self):
        rows = read_csv(self.reader)
        rows[1][2] = ""
        write_csv(self.reader, rows)
        report = self.run_report()
        self.assertEqual(report["readers"]["rows"]["incomplete"], 1)
        self.assertEqual(report["primary"]["n_families"], 1)
        self.reader.unlink()
        report = self.run_report()
        self.assertEqual(report["readers"]["rows"]["absent"], 2)
        self.assertIsNone(report["penalized_a_minus_b"])

    def test_exposure(self):
        self.dyads.write_text('{"cake":"x","tea":"x"}')
        with self.assertRaises(ValueError):
            self.run_report()
        self.dyads.write_text('{"cake":"x","tea":"y"}')
        path = self.dir / "assignments.json"
        plan = read_json(path)
        plan[self.reader.name] = [c["case_id"] for c in self.cases[:2]]
        path.write_text(json.dumps(plan))
        with self.assertRaises(ValueError):
            self.run_report()

    def test_sheet_integrity(self):
        rows = read_csv(self.reader)
        for col, value in [(0, "wrong"), (1, "modified"), (3, "unknown")]:
            invalid = [row[:] for row in rows]
            invalid[1][col] = value
            write_csv(self.reader, invalid)
            with self.assertRaises(ValueError):
                self.run_report()
        write_csv(self.reader, rows + rows[1:])
        with self.assertRaises(ValueError):
            self.run_report()

    def test_forecast_integrity(self):
        for bad in [self.records[0], dict(self.records[0], case_id="unknown"),
                    dict(self.records[0], model="wrong")]:
            dump(self.a, [self.records[0], bad])
            with self.assertRaises(ValueError):
                self.run_report()


if __name__ == "__main__":
    unittest.main()
