"""Regression checks for the offline pilot and an optional Inspect installation."""
import csv
import importlib.util
import json
import tempfile
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path
from statistics import mean

from pilot import AXES, EXAMPLE, assign, expand, write_sheets
from subtext_demo import CASES, brier_loss, prompt


class TestScoring(unittest.TestCase):
    def test_loss_boundaries(self):
        self.assertEqual(brier_loss([100, 0, 0], [5, 0, 0]), 0)
        self.assertEqual(brier_loss([0, 100, 0], [5, 0, 0]), 2)

    def test_split(self):
        self.assertAlmostEqual(brier_loss([60, 20, 20], [3, 1, 1]), 0.56)
        self.assertAlmostEqual(brier_loss([100, 0, 0], [3, 1, 1]), 0.8)
        self.assertAlmostEqual(brier_loss([0, 0, 100], [3, 1, 1]), 1.6)

    def test_demo(self):
        self.assertAlmostEqual(mean(brier_loss(c.forecast, c.counts) for c in CASES), 0.445)
        for case in CASES:
            self.assertNotIn(str(list(case.counts)), prompt(case))
            self.assertNotIn(str(list(case.forecast)), prompt(case))

    def test_bad_forecasts(self):
        for p in [[-5, 5, 100], [20, 10, 1], [50, 50], [True, 98, 1], [0.5, 0.5, 99]]:
            with self.assertRaises(ValueError):
                brier_loss(p, [3, 1, 1])
        with self.assertRaises(ValueError):
            brier_loss([0, 0, 100], [0, 0, 0])


class TestDesign(unittest.TestCase):
    def test_six_views(self):
        rows = expand([EXAMPLE])
        self.assertEqual(len(set(x['chat'] for x in rows)), 6)
        for row in rows:
            self.assertTrue(row['chat'].endswith(EXAMPLE['request'] + '\n' + EXAMPLE[row['variant']]))

    def test_block_assignment(self):
        # Copies test assignment mechanics only. They do not create independent situations.
        families = [dict(EXAMPLE, family=str(i)) for i in range(12)]
        rows, sheets = assign(families)
        self.assertEqual((len(rows), len(sheets)), (72, 30))
        family_map = {r['case_id']: r['family'] for r in rows}
        frequencies = Counter()
        for sheet in sheets:
            self.assertEqual(len(sheet), 12)
            self.assertEqual(len({family_map[r['case_id']] for r in sheet}), 12)
            for item in sheet:
                self.assertEqual(set(item), {'case_id', 'chat'})
                frequencies[item['case_id']] += 1
        self.assertEqual(frequencies, Counter({key: 5 for key in family_map}))
        self.assertEqual(assign(families), (rows, sheets))
        self.assertNotEqual(assign(families, seed=43), (rows, sheets))

    def test_round_ids_reject_stale_joins(self):
        old, _ = assign([EXAMPLE])
        updated, _ = assign([dict(EXAMPLE, request="jo: can you go?")])
        self.assertTrue({r["case_id"] for r in old}.isdisjoint(r["case_id"] for r in updated))
        with self.assertRaises(ValueError):
            expand([dict(EXAMPLE, family=" cake")])

    def test_malformed_input(self):
        for rows in ([], [EXAMPLE, EXAMPLE], [dict(EXAMPLE, plain=EXAMPLE['subtle'])],
                     [dict(EXAMPLE, competing='  ')], [dict(EXAMPLE, intention='private')]):
            with self.assertRaises(ValueError):
                expand(rows)

    def test_cli(self):
        script = str(Path(__file__).with_name("pilot.py"))
        with tempfile.TemporaryDirectory() as folder:
            for flags in [[], ["--out", str(Path(folder) / "sheets")]]:
                run = subprocess.run([sys.executable, "-B", script, *flags], check=True,
                                     capture_output=True, text=True)
                self.assertIn("6 chats", run.stdout)

    def test_exports(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "sheets"
            with self.assertRaises(ValueError):
                write_sheets([EXAMPLE, dict(EXAMPLE, family="copy")], out)
            self.assertFalse(out.exists())
            write_sheets([dict(EXAMPLE, request='=2+2')], out)
            self.assertEqual(len(list(out.glob('reader-*.csv'))), 30)
            key = json.loads((out / 'facilitator-only.json').read_text())
            self.assertEqual(len(key), 6)
            assignments = json.loads((out / "assignments.json").read_text())
            inputs = [json.loads(x) for x in (out / "model-input.jsonl").read_text().splitlines()]
            self.assertEqual({r["case_id"] for r in inputs}, {r["case_id"] for r in key})
            self.assertTrue(all(set(x) == {"case_id", "chat", "variant"} for x in inputs))
            for file in out.glob('*.csv'):
                with file.open(encoding='utf-8', newline='') as source:
                    row = next(csv.DictReader(source))
                    self.assertEqual(assignments[file.name], [row["case_id"]])
                    self.assertEqual(set(row), {'case_id', 'chat', *AXES})
                    self.assertFalse(row['chat'].startswith('='))
            with self.assertRaises(FileExistsError):
                write_sheets([EXAMPLE], out)


class TestInspect(unittest.TestCase):
    def test_forecast_contract(self):
        from inspect_export import parse_forecast
        valid = dict(commitment=[50, 25, 25, 0], willingness=[30, 60, 10],
                     irritation=[5, 75, 20])
        raw = json.dumps(valid)
        self.assertEqual(parse_forecast(raw), valid)
        for bad in (None, "", "declined", "null", "{}", "[]", "prefix " + raw,
                    '{"commitment":[],' + raw[1:], json.dumps(dict(valid, extra=[])),
                    json.dumps(dict(valid, commitment=[40, 40, 20])),
                    json.dumps(dict(valid, willingness=[False, 100, 0])),
                    json.dumps(dict(valid, irritation=[0.0, 100, 0])),
                    json.dumps(dict(valid, irritation=[10, 20, 30])),
                    json.dumps(dict(valid, irritation=[-1, 100, 1]))):
            self.assertIsNone(parse_forecast(bad))

    def test_export_contract(self):
        from types import SimpleNamespace as Obj
        from inspect_export import export_rows
        meta = Obj(task="read_subtext", model="provider/model")
        header = Obj(status="success", eval=meta, results=Obj(total_samples=1))
        sample = Obj(id="003", epoch=1, error=None, output=Obj(completion="ok"))
        row = {"model": meta.model, "case_id": "003"}
        self.assertEqual(export_rows(header, [sample]), [dict(row, forecast=None)])
        meta.task = "reply_to_sam"
        self.assertEqual(export_rows(header, [sample]), [dict(row, reply="ok")])
        sample.error = True
        self.assertEqual(export_rows(header, [sample]), [dict(row, reply=None)])
        for batch in ([], [sample, sample], [Obj(id="003", epoch=2)]):
            with self.assertRaises(ValueError):
                export_rows(header, batch)
        meta.task = "scripted_subtext_demo"
        with self.assertRaises(ValueError):
            export_rows(header, [sample])
        meta.task, header.status = "read_subtext", "cancelled"
        with self.assertRaises(ValueError):
            export_rows(header, [sample])

    @unittest.skipUnless(importlib.util.find_spec('inspect_ai'), 'Optional Inspect package absent')
    def test_mock_log_export(self):
        from inspect_ai import eval as inspect_eval
        from inspect_export import export
        from tasks import reply_to_sam
        with tempfile.TemporaryDirectory() as folder:
            logs = inspect_eval(reply_to_sam(), model="mockllm/model", display="none",
                                limit=1, score=False, log_dir=folder, log_format="eval")
            self.assertEqual(logs[0].status, "success")
            path, = Path(folder).rglob("*.eval")
            dest = Path(folder) / "replies.jsonl"
            export(path, dest)
            record = json.loads(dest.read_text(encoding="utf-8"))
            self.assertEqual(set(record), {"case_id", "model", "reply"})
            self.assertEqual(record["case_id"], "1")
            self.assertEqual(record["model"], logs[0].eval.model)
            with self.assertRaises(FileExistsError):
                export(path, dest)

    @unittest.skipUnless(importlib.util.find_spec('inspect_ai'), 'Optional Inspect package absent')
    def test_prompts(self):
        from tasks import samples, read_subtext, reply_to_sam, PROMPT_VERSION
        readings, replies = samples(), samples(reply=True)
        self.assertEqual([item.id for item in readings], list(range(1, 7)))
        self.assertEqual([item.id for item in replies], [1, 3, 5])
        self.assertIn("nonnegative", readings[0].input)
        for item in replies:
            self.assertNotIn('willingness', item.input)
            self.assertNotIn('reluctant', item.input)
            self.assertEqual(item.input.split('\n\n')[0], readings[item.id - 1].input.split('\n\n')[0])
        self.assertEqual(read_subtext().version, PROMPT_VERSION)
        self.assertEqual(reply_to_sam().version, PROMPT_VERSION)

    @unittest.skipUnless(importlib.util.find_spec('inspect_ai'), 'Optional Inspect package absent')
    def test_reviewed_input(self):
        from tasks import samples
        with tempfile.TemporaryDirectory() as folder:
            src = Path(folder) / "model-input.jsonl"
            one = dict(case_id="003", chat="could you help?\nsure", variant="subtle")
            two = dict(one, case_id="004", variant="plain", chat="could you help?\nyes")
            src.write_text(json.dumps(one) + "\n" + json.dumps(two), encoding="utf-8")
            with self.assertRaises(ValueError):
                samples(input_path=str(src))
            with self.assertRaises(ValueError):
                samples(allow_reviewed=True)
            read = samples(False, str(src), True)
            reply = samples(True, str(src), True)
            self.assertEqual([s.id for s in read], ["003", "004"])
            self.assertEqual([s.id for s in reply], ["003"])
            for item in (read[0], reply[0]):
                self.assertTrue(item.input.startswith(one["chat"] + "\n\n"))
                self.assertNotIn("subtle", item.input)
                self.assertNotIn("003", item.input)
            for bad in ("", 'null', json.dumps(one) + "\n" + json.dumps(one),
                        json.dumps(dict(one, votes=[2, 3, 0])), json.dumps(dict(one, chat=" ")),
                        json.dumps(dict(one, variant="other")), json.dumps(dict(one, case_id=3)),
                        '{"case_id":"x",' + json.dumps(one)[1:]):
                src.write_text(bad, encoding="utf-8")
                with self.assertRaises(ValueError):
                    samples(False, str(src), True)


if __name__ == '__main__':
    unittest.main()
