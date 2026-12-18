"""Fictional inputs only. No model, network or real data."""
import io
import json
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import external
from study_cases import Case, stamp


def fictional(index):
    return Case(f"private-{index}", "hidden-group", "hidden-unit",
                {"answer": {"Y": "I packed the tickets."},
                 "qa": {"X": f"Is seat {index} taken?", "Y": "I packed the tickets."},
                 "full": {"context": "Two travelers", "X": f"Is seat {index} taken?",
                          "Y": "I packed the tickets."}},
                "Test question", tuple("ABCDEFGH"), (3, 2, 0, 0, 0, 0, 0, 0))


class ExternalTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "exchange"
        self.path = Path(tmp.name) / "replies.jsonl"
        rows = [fictional(1), fictional(2)]
        mock = patch.object(external.study_cases, "cases", return_value=rows)
        mock.start()
        self.addCleanup(mock.stop)
        self.plan, size = external.build_plan("pairs", "fictional")
        self.assertEqual((len(self.plan), size), (5, 8))
        self.records = [{"hash": key, "text": "[60,40,0,0,0,0,0,0]"} for key in self.plan]

    def write(self, records):
        self.path.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")

    def test_private_exclusive_export(self):
        path = self.folder / "pairs.prompts.jsonl"
        external.export_prompts(path, self.plan)
        before = path.read_text(encoding="utf-8")
        self.assertEqual(path.stat().st_mode & 0o077, 0)
        self.assertEqual(self.folder.stat().st_mode & 0o077, 0)
        self.assertEqual(len(before.splitlines()), 5)
        for line in before.splitlines():
            row = json.loads(line)
            self.assertEqual(set(row), {"hash", "prompt"})
            self.assertEqual(row["hash"], stamp(row["prompt"]))
            self.assertNotIn("hidden-", line)
            self.assertNotIn("private-", line)
        with self.assertRaises(FileExistsError):
            external.export_prompts(path, self.plan)
        self.assertEqual(before, path.read_text(encoding="utf-8"))

    def test_contract_views_and_raw_strings(self):
        self.assertEqual(len(external.build_plan("smoke", "fictional")[0]), 2)
        for name in ("cei", "csc"):
            self.assertEqual(len(external.build_plan(name, "fictional")[0]), 3)
        self.records[0]["text"] = "  no JSON\n"
        self.records[1]["text"] = ""
        self.write(reversed(self.records))
        result = external.import_responses(self.path, self.plan)
        self.assertEqual(result, {r["hash"]: r["text"] for r in self.records})
        with redirect_stdout(io.StringIO()) as out:
            external.main(["import", "pairs", "fictional", "--responses", str(self.path)])
        self.assertIn("2 invalid forecasts retained", out.getvalue())

    def test_reject_bad_coverage_and_schema(self):
        first, *rest = self.records
        for records in (rest, [first, *rest, first], [dict(first, hash="other"), *rest],
                        [dict(first, text=None), *rest], [dict(first, metadata="hidden"), *rest]):
            with self.subTest(records=records):
                self.write(records)
                with self.assertRaises(ValueError):
                    external.import_responses(self.path, self.plan)
        for line in ('{"hash":"a","hash":"b","text":"wrong"}', "{", ""):
            self.path.write_text(line + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Malformed JSON"):
                external.import_responses(self.path, self.plan)


if __name__ == "__main__":
    unittest.main()
