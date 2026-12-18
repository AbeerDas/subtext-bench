"""Aggregate-only checks for the local dashboard and the results history. No private data or provider needed."""
import contextlib
import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import dashboard

STEP_STATUSES = {"done", "now", "next", "later", "on-hold"}
CHECK_STATUSES = {"open", "planned", "running", "fixed"}
SEVERITIES = {"critical", "major", "minor"}
SCORED_TESTS = {"pairs", "contrast", "cei", "csc"}


def keys(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield k
            yield from keys(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from keys(v)


class ResultsHistory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = dashboard.load()

    def test_runs_hold_aggregates_only(self):
        self.assertTrue(self.data["runs"])
        for run in self.data["runs"]:
            self.assertFalse({"text", "hash", "prompt", "votes"} & set(keys(run)), run["id"])
            for model in run["models"].values():
                # A retried network failure is fine. Many would mean an unreliable run.
                self.assertLessEqual(model["run"]["failed"], 0.05 * model["run"]["returned"])
                for v in model["views"].values():
                    self.assertAlmostEqual(v["loss"], (v["valid_only"] * (v["n"] - v["invalid"]) + 2 * v["invalid"]) / v["n"], 6)

    def test_newer_emotion_claims(self):
        run = next(r for r in self.data["runs"] if r["id"] == "2026-12-17-strong-emotion")
        rows, ref = run["comparison"].values(), run["references"]
        self.assertEqual(len(rows), 6)
        self.assertEqual(run["shared_rows"], 290)
        for r in rows:
            self.assertGreater(r["shared_rows"], ref["even_split"])
            self.assertLess(r["softened_one_weight"], ref["even_split"])
            self.assertGreater(r["softened_one_weight"], ref["usual_mix"])
            self.assertGreater(r["favorite_probability"], r["favorite_vote_share"])
        soft = [r["softened_one_weight"] for r in rows]
        self.assertLess(max(soft) - min(soft), .015)

    def test_status_vocabulary(self):
        status = self.data["status"]
        self.assertTrue({r["status"] for r in status["roadmap"]} <= STEP_STATUSES)
        self.assertTrue({c["status"] for c in status["checks"]} <= CHECK_STATUSES)
        self.assertTrue({c["severity"] for c in status["checks"]} <= SEVERITIES)
        self.assertTrue({f["test"] for f in status["findings"]} <= SCORED_TESTS)
        self.assertEqual(len({c["name"] for c in status["checks"]}), len(status["checks"]))

    def test_build_escapes_closing_tags(self):
        data = copy.deepcopy(self.data)
        data["status"]["stage"] = "</script><script>alert(1)</script>"
        html = dashboard.build(data)
        self.assertNotIn(dashboard.DATA_SLOT, html)
        self.assertNotIn("<script src=", html)
        self.assertNotIn("/Users/", html)
        embedded = html.split("const EMBEDDED = ", 1)[1].split(";\nconst PILOT_LABELS", 1)[0]
        self.assertNotIn("<", embedded)
        self.assertEqual(json.loads(embedded)["status"]["stage"], data["status"]["stage"])

    def test_build_with_references(self):
        references = {"schema": 1, "tests": {
            "pairs": {"rows": 200, "references": [{"key": "word_counter_reply", "label": "Word counter </script>", "description": "Reads the reply.", "loss": 0.44}]},
            "cei": {"rows": 300, "references": [{"key": "type_mix", "label": "Same type", "description": "Never reads it.", "loss": 0.83, "favorite_vote_share": 0.27}]},
        }}
        with self.results_copy() as folder:
            (folder / "references.json").write_text(json.dumps(references))
            data = dashboard.load()
        self.assertEqual(data["references"], references)
        html = dashboard.build(data)
        embedded = html.split("const EMBEDDED = ", 1)[1].split(";\nconst PILOT_LABELS", 1)[0]
        self.assertNotIn("<", embedded)
        self.assertEqual(json.loads(embedded)["references"], references)

    def test_build_without_references(self):
        with self.results_copy() as folder:
            (folder / "references.json").unlink(missing_ok=True)
            data = dashboard.load()
        self.assertIsNone(data["references"])
        self.assertIsNone(json.loads(dashboard.build(data).split("const EMBEDDED = ", 1)[1].split(";\nconst PILOT_LABELS", 1)[0])["references"])

    def test_load_names_a_broken_reference(self):
        broken = {"schema": 1, "tests": {"contrast": {"rows": 200, "references": [{"key": "usual_mix", "label": "Usual mix", "description": "d", "loss": 0.56}]}}}
        with self.results_copy() as folder:
            (folder / "references.json").write_text(json.dumps(broken))
            with self.assertRaisesRegex(ValueError, r"references.json contrast reference usual_mix is missing \['by_screen'\]"):
                dashboard.load()

    @contextlib.contextmanager
    def results_copy(self):
        with tempfile.TemporaryDirectory() as folder:
            copy_of = Path(folder) / "results"
            shutil.copytree(dashboard.RESULTS, copy_of)
            original, dashboard.RESULTS = dashboard.RESULTS, copy_of
            try:
                yield copy_of
            finally:
                dashboard.RESULTS = original

    def test_load_names_a_broken_run(self):
        with tempfile.TemporaryDirectory() as folder:
            copy_of = Path(folder) / "results"
            shutil.copytree(dashboard.RESULTS, copy_of)
            run = json.loads((copy_of / "runs/2026-12-17-strong-emotion.json").read_text())
            del run["models"]["opus"]["confidence"]
            (copy_of / "runs/2026-12-17-strong-emotion.json").write_text(json.dumps(run))
            original, dashboard.RESULTS = dashboard.RESULTS, copy_of
            try:
                with self.assertRaisesRegex(ValueError, "2026-12-17-strong-emotion.json model opus is missing"):
                    dashboard.load()
            finally:
                dashboard.RESULTS = original


if __name__ == "__main__":
    unittest.main()
