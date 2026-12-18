"""Synthetic checks for the free reference forecasts. No public data download required."""
import csv
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import circa_task as ct
import grade
import references as rf
from public_circa import COLUMNS
from study_cases import Case

RESULTS = Path(__file__).resolve().parent / "results"


def row(key, unit, counts, group="g", situation="s"):
    return Case(key, group, unit, {"full": {"situation": situation}}, "Question?",
                tuple(f"option {i}" for i in range(len(counts))), counts)


class MixTests(unittest.TestCase):
    def test_usual_mix_leaves_out_the_whole_unit(self):
        rows = [row("a1", "a", (3, 0)), row("a2", "a", (0, 3)), row("b1", "b", (2, 1))]
        mix = rf.held_out_mix(rows)
        self.assertEqual(mix["a1"], [2 / 3, 1 / 3])
        self.assertEqual(mix["a2"], mix["a1"])
        self.assertEqual(mix["b1"], [.5, .5])

    def test_group_mix_reads_only_its_group_outside_the_unit(self):
        rows = [row("a1", "a", (4, 0), "x"), row("a2", "a", (0, 4), "y"),
                row("b1", "b", (1, 3), "x"), row("c1", "c", (3, 1), "y")]
        mix = rf.held_out_mix(rows, lambda r: r.group)
        self.assertEqual(mix["a1"], [.25, .75])
        self.assertEqual(mix["a2"], [.75, .25])
        self.assertEqual(mix["b1"], [1, 0])
        with self.assertRaises(ValueError):
            rf.held_out_mix(rows[:3], lambda r: r.group)

    def test_other_groups_mix_never_reads_its_own_group(self):
        rows = [row("a", "a", (3, 0), "x"), row("b", "b", (0, 3), "x"), row("c", "c", (1, 2), "y")]
        mix = rf.other_groups_mix(rows, lambda r: r.group)
        self.assertEqual(mix["a"], [1 / 3, 2 / 3])
        self.assertEqual(mix["c"], [.5, .5])

    def test_commonest_is_certain_and_splits_ties(self):
        named = rf.commonest({"one": [.2, .5, .3], "tie": [.4, .4, .2]})
        self.assertEqual(named, {"one": [0, 1, 0], "tie": [.5, .5, 0]})

    def test_half_yes_no_on_circa_options(self):
        p = rf.half_yes_no([Case("k", "g", "0", {}, "Question?", ct.ORDER, (3,) + (0,) * 7)])["k"]
        self.assertEqual(p, [.5, .5] + [0] * 6)
        self.assertEqual(grade.loss(p, (3,) + (0,) * 7), .5)

    def test_readers_each_other(self):
        k = 8
        loss, share = rf.readers_each_other([row("u", "u", (3,) + (0,) * (k - 1))])
        p = [.5 + .5 / k] + [.5 / k] * (k - 1)
        self.assertAlmostEqual(loss, grade.loss(p, (1,) + (0,) * (k - 1)))
        self.assertEqual(share, 1)
        # In a three-way split the other two readers never chose the held-out reader's emotion.
        _, share = rf.readers_each_other([row("s", "s", (1, 1, 1) + (0,) * (k - 3))])
        self.assertEqual(share, 0)


class SituationTests(unittest.TestCase):
    def test_agreeing_writers_keep_the_raw_situation_rate(self):
        rows = [row(f"{s}{w}", f"{s}{w}", counts, situation=s)
                for s, counts in (("x", (4, 0)), ("y", (0, 4)), ("z", (1, 3)))
                for w in range(3)]
        pulled, chosen = rf.situation_rate(rows, lambda r: r.views["full"]["situation"])
        self.assertEqual(chosen, [0, 0, 0])
        self.assertEqual(pulled, rf.held_out_mix(rows, lambda r: r.views["full"]["situation"]))

    def test_pull_is_chosen_without_the_situation_own_votes(self):
        others = (("y", ((0, 4), (1, 3), (3, 1))), ("z", ((3, 1), (2, 2), (4, 0))),
                  ("v", ((1, 3), (0, 4), (2, 2))))
        situation = lambda r: r.views["full"]["situation"]
        chosen = []
        for x in (((4, 0), (3, 1), (1, 3)), ((4, 0), (4, 0), (3, 1))):
            rows = [row(f"{s}{w}", f"{s}{w}", counts, situation=s)
                    for s, panel in (("x", x),) + others for w, counts in enumerate(panel)]
            chosen.append(rf.situation_rate(rows, situation)[1])
        # Changing x's votes moves every other situation's pull but not x's own.
        self.assertEqual(chosen[0][0], chosen[1][0])
        self.assertNotEqual(chosen[0][1:], chosen[1][1:])

    def test_pull_at_the_edge_refuses(self):
        rows = [row(f"{s}{w}", f"{s}{w}", counts, situation=s)
                for s in ("x", "y", "z") for w, counts in enumerate(((4, 0), (0, 4)))]
        with self.assertRaises(ValueError):
            rf.situation_rate(rows, lambda r: r.views["full"]["situation"])


class WordCounterTests(unittest.TestCase):
    def test_reply_blocking_drops_the_matching_training_reply(self):
        lines = [(1, "t1", "Coming tonight?", "Warm!", "yes#yes#no#no"),
                 (2, "t2", "Hungry?", "warm", "yes#yes#yes#yes#yes"),
                 (3, "t2", "Tired?", "cold", "no#no#no#no#no"),
                 (4, "t1", "Free later?", "cold", "no#no#no#no")]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "circa.tsv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.writer(stream, delimiter="\t")
                writer.writerow(COLUMNS)
                for i, context, question, answer, votes in lines:
                    writer.writerow([i, context, question, "", answer, votes, "", ""])
            scored = [SimpleNamespace(key="circa-1")]
            seen = rf.word_counter(path, scored)["answer"]["circa-1"]
            blocked = rf.word_counter(path, scored, block_replies=True)["answer"]["circa-1"]
            self.assertGreater(seen[0], seen[1])
            self.assertLess(blocked[0], blocked[1])
            with self.assertRaises(ValueError):
                rf.word_counter(path, [SimpleNamespace(key="circa-9")])


@unittest.skipUnless((RESULTS / "references.json").is_file(), "references.json not built")
class LayoutTests(unittest.TestCase):
    def test_saved_layout_matches_the_pilot(self):
        saved = json.loads((RESULTS / "references.json").read_text(encoding="utf-8"))
        pilot = json.loads((RESULTS / "pilot.json").read_text(encoding="utf-8"))["tasks"]
        self.assertEqual(saved["schema"], 1)
        self.assertEqual(set(saved["tests"]), {"pairs", "contrast", "cei", "csc"})
        for task, test in saved["tests"].items():
            refs = {r["key"]: r for r in test["references"]}
            self.assertEqual(test["rows"], pilot[task]["rows"])
            self.assertEqual(len(refs), len(test["references"]))
            self.assertAlmostEqual(refs["usual_mix"]["loss"], pilot[task]["prior"], places=6)
            self.assertAlmostEqual(refs["even_split"]["loss"], pilot[task]["uniform"], places=6)
            for ref in test["references"]:
                self.assertTrue(ref["label"] and ref["description"])
                self.assertTrue(0 <= ref["loss"] <= 2)
                if task == "contrast":
                    self.assertEqual(ref["by_screen"]["shift"]["reversals"], 46)
                    self.assertEqual(ref["by_screen"]["stable"]["same_majority"], 49)
                if task == "cei":
                    self.assertTrue(0 <= ref["favorite_vote_share"] <= 1)


if __name__ == "__main__":
    unittest.main()
