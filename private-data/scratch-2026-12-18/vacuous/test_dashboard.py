"""Aggregate-only checks for the local dashboard and the results history. No private data or provider needed."""
import json
import unittest

import dashboard

STEP_STATUSES = {"done", "now", "next", "later", "on-hold"}
CHECK_STATUSES = {"open", "planned", "running", "fixed"}
SEVERITIES = {"critical", "major", "minor"}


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
                self.assertEqual(model["run"]["failed"], 0)
                for v in model["views"].values():
                    self.assertAlmostEqual(v["loss"], (v["valid_only"] * (v["n"] - v["invalid"]) + 2 * v["invalid"]) / v["n"], 6)

    def test_strong_emotion_claims(self):
        run = next(r for r in self.data["runs"] if r["id"] == "2026-12-17-strong-emotion")
        rows = run["comparison"].values()
        self.assertEqual(len(rows), 6)
        self.assertEqual(run["shared_rows"], 290)
        for r in rows:
            self.assertGreater(r["shared_rows"], run["references"]["even_split"])
            self.assertLess(r["softened_toward_even"], run["references"]["even_split"])
            self.assertGreater(r["favorite_probability"], r["favorite_vote_share"])
        soft = [r["softened_toward_even"] for r in rows]
        self.assertLess(max(soft) - min(soft), .015)

    def test_status_vocabulary(self):
        status = self.data["status"]
        self.assertTrue({r["status"] for r in status["roadmap"]} <= STEP_STATUSES)
        self.assertTrue({c["status"] for c in status["checks"]} <= CHECK_STATUSES)
        self.assertTrue({c["severity"] for c in status["checks"]} <= SEVERITIES)
        self.assertEqual(len({c["name"] for c in status["checks"]}), len(status["checks"]))

    def test_build(self):
        html = dashboard.build(self.data)
        self.assertNotIn(dashboard.DATA_SLOT, html)
        self.assertNotIn("<script src=", html)
        self.assertNotIn("/Users/", html)
        embedded = html.split("const EMBEDDED = ", 1)[1].split(";\nconst PILOT_LABELS", 1)[0]
        self.assertNotIn("<", embedded)
        self.assertEqual(json.loads(embedded)["status"], self.data["status"])


if __name__ == "__main__":
    unittest.main()
