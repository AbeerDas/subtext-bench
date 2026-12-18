"""Synthetic conformance and split tests. No network, model or downloaded corpus."""
import io
import json
import tomllib
import unittest
from pathlib import Path

import circa_task as ct
from circa_pairs import choose, components
from forecast_task import parse, plan, prompt
from local_probe import run, unpermute
from study_cases import cei_case, stamp
from test_circa_task import fixture


class Portability(unittest.TestCase):
    def test_contract(self):
        fixture_file = Path(__file__).with_name("conformance.toml")
        fixture_data = tomllib.loads(fixture_file.read_text())
        items, preds = [], {}
        for record in fixture_data["cases"]:
            key = record["id"]
            items.append(ct.Item(key, "", tuple(record["votes"])))
            preds[key] = parse(record.get("raw"), 8)
            self.assertEqual(preds[key], ct.parse(record.get("raw")))
            self.assertEqual(preds[key] is not None, record["valid"])
            self.assertAlmostEqual(ct.summarize([items[-1]], {key: preds[key]})["penalized"],
                                   record["loss"])
        scores = ct.summarize(items, preds)
        for k in scores:
            self.assertAlmostEqual(scores[k], fixture_data["expected"][k])
        votes = {x.case_id: x.counts for x in items}
        for pair in fixture_data["pairs"]:
            a, b = pair["left"], pair["right"]
            matched = (ct.loss(preds[a], votes[a]) + ct.loss(preds[b], votes[b])) / 2
            swapped = (ct.loss(preds[b], votes[a]) + ct.loss(preds[a], votes[b])) / 2
            for k, v in [("matched", matched), ("swapped", swapped), ("gain", swapped - matched)]:
                self.assertAlmostEqual(v, pair[k])

    def test_strict(self):
        self.assertEqual(parse("[1,99]", 2), [1, 99])
        for bad in (None, "", [], "[true,99]", "[-1,101]", "[5,95,0]", "[1,99.0]",
                    "[100,1]", "[100,0] please", "```json\n[100,0]\n```"):
            self.assertIsNone(parse(bad, 2))

    def test_views(self):
        row = ct.select(fixture())[0]
        for view, fields in ct.FIELDS.items():
            projected = ct.project(row, view)
            self.assertEqual(tuple(ct.body(projected)), fields)
            self.assertEqual(projected.counts, row.counts)
            self.assertEqual(projected.case_id, row.case_id)
        self.assertEqual(ct.project(row, "full"), row)
        with self.assertRaises(ValueError):
            ct.project(row, "target")

    def test_cei_hidden(self):
        source = dict(id="hidden", sd_listener_role="team", sd_speaker_role="lead",
                      sd_situation="An announcement", sd_utterance="ok",
                      sl_plutchik_primary_1="joy", sl_plutchik_primary_2="anger",
                      sl_plutchik_primary_3="fear", Notes="hidden", gold_standard="hidden")
        row = cei_case("hidden", source)
        self.assertEqual(sum(row.counts), 3)
        self.assertEqual(set(row.views["answer"]), {"utterance"})
        jobs = plan("cei", [row, row], row.views)
        self.assertEqual(len(jobs), 2)
        for key, text in jobs.items():
            self.assertNotIn("hidden", text)
            self.assertEqual(key, stamp(text))
        self.assertNotIn("team", prompt("cei", row, "answer"))
        self.assertEqual(unpermute([.8, .2], (1, 0)), [.2, .8])
        output = io.StringIO()
        def uniform(text, n):
            self.assertNotIn("hidden", text)
            return [1 / n] * n, .5
        run([row], uniform, output)
        self.assertEqual(set(json.loads(output.getvalue())["results"]), set(row.views))
        with self.assertRaises(ValueError):
            cei_case("hidden", dict(source, sl_plutchik_primary_2="unknown"))

    def test_transitive_block_and_reordering(self):
        def row(key, q, c, a):
            return {"id": str(key), "context": "A", "question-X": q,
                    "canquestion-X": c, "answer-Y": a}
        rows = [row(0, "Which?", "q1", "smoke"), row(1, "Q1?", "q2", "noise"),
                row(2, "Q2?", "q3", "same"), row(3, "other", "", "same"),
                row(4, "x", "", "SMOKE!"), row(5, "y", "", "SMOKE!"),
                row(6, "new", "", "fresh"), row(7, "different", "", "fresh")]
        self.assertEqual(components(rows)[0], components(rows)[2])
        for data in (rows, rows[::-1]):
            pairs = choose(data, {"0"}, per_setting=1)
            self.assertEqual([[data[i]["id"] for i in pair] for pair in pairs], [["6", "7"]])
        with self.assertRaises(ValueError):
            choose(rows, {"0"}, per_setting=2)
