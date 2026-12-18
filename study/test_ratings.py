"""Checks of the reader ratings format, the draft exclusions and the readers-moved rule, on hand-made files only."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from study import ratings

ROOT = Path(__file__).resolve().parent.parent


def vote(reader, family, version, willingness, commitment="yes", irritation="no_sign"):
    return dict(reader=reader, family=family, version=version, commitment=commitment, willingness=willingness,
                irritation=irritation)


def reader(name, attention_failed=0, obvious_missed=0, used_ai="no"):
    return dict(reader=name, attention_failed=attention_failed, obvious_missed=obvious_missed, used_ai=used_ai)


def panel(family, version, reluctant, total, start):
    """`total` votes on one version from readers named start onward, the first `reluctant` of them reluctant."""
    return [vote(f"r{start + i}", family, version, "reluctant" if i < reluctant else "comfortable")
            for i in range(total)]


def build(moves=((3, 6), (2, 5)), stub=True, kinds=None):
    """A file of hedged families, each with welcome and burden panels of 15 readers whose reluctant counts are
    given as (welcome, burden), so each family's move is (burden - welcome) / 15."""
    kinds = kinds or ["hedged"] * len(moves)
    families, votes = [], []
    for i, ((low, high), kind) in enumerate(zip(moves, kinds)):
        name = f"F{i}"
        families.append(dict(family=name, kind=kind, setting="personal", versions=["welcome", "burden", "none"]))
        votes += panel(name, "welcome", low, 15, 0) + panel(name, "burden", high, 15, 15)
    readers = [reader(f"r{i}") for i in range(30)]
    return dict(schema=ratings.SCHEMA, stub=stub, notice="test", phase="pilot", families=families,
                readers=readers, ratings=votes)


class Validate(unittest.TestCase):
    def test_an_invented_file_never_passes_as_real(self):
        from study import stub_ratings
        for phase in ("pilot", "main"):
            data = stub_ratings.generate(phase)
            data["stub"] = False
            with self.assertRaisesRegex(ValueError, "STUB markers"):
                ratings.validate(data)

    def test_accepts_a_good_file_unchanged(self):
        data = build()
        self.assertIs(ratings.validate(data), data)

    def test_refuses_each_kind_of_bad_entry(self):
        def broken(change):
            data = copy.deepcopy(build())
            change(data)
            return data

        cases = {
            "missing stub": lambda d: d.pop("stub"),
            "stub not a bool": lambda d: d.update(stub="no"),
            "unknown field": lambda d: d.update(extra=1),
            "wrong schema": lambda d: d.update(schema="reader-ratings-0"),
            "unknown phase": lambda d: d.update(phase="trial"),
            "label outside AXES": lambda d: d["ratings"][0].update(willingness="annoyed"),
            "unknown version": lambda d: d["ratings"][0].update(version="irrelevant"),
            "unknown reader": lambda d: d["ratings"][0].update(reader="nobody"),
            "number for a reader id": lambda d: d["ratings"][0].update(reader=7),
            "family lacks no history": lambda d: d["families"][0].update(versions=["welcome", "burden"]),
            "repeated family": lambda d: d["families"].append(dict(d["families"][0])),
            "unknown kind": lambda d: d["families"][0].update(kind="sarcastic"),
            "check count out of range": lambda d: d["readers"][0].update(attention_failed=3),
            "check count as a bool": lambda d: d["readers"][0].update(obvious_missed=True),
            "unknown AI answer": lambda d: d["readers"][0].update(used_ai="maybe"),
            "missing rating field": lambda d: d["ratings"][0].pop("irritation"),
        }
        for name, change in cases.items():
            with self.subTest(name), self.assertRaises(ValueError):
                ratings.validate(broken(change))

    def test_refuses_two_versions_of_one_family_for_one_reader(self):
        data = build()
        data["ratings"].append(vote("r0", "F0", "burden", "comfortable"))
        with self.assertRaisesRegex(ValueError, "second rating"):
            ratings.validate(data)

    def test_error_never_quotes_the_bad_value(self):
        data = build()
        data["ratings"][3]["willingness"] = "a private phrase"
        with self.assertRaises(ValueError) as caught:
            ratings.validate(data)
        self.assertIn("Rating 3", str(caught.exception))
        self.assertNotIn("a private phrase", str(caught.exception))


class Load(unittest.TestCase):
    def test_round_trip_and_repeated_keys(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "STUB-test.json"
            path.write_text(json.dumps(build()), encoding="utf-8")
            self.assertEqual(ratings.load(path), build())
            path.write_text('{"schema": "a", "schema": "b"}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                ratings.load(path)


class Exclusions(unittest.TestCase):
    def test_first_rule_wins_and_paid_rules_follow(self):
        data = build()
        data["readers"][0] = reader("r0", attention_failed=2, obvious_missed=3, used_ai="yes")
        data["readers"][1] = reader("r1", attention_failed=1, obvious_missed=2)
        data["readers"][2] = reader("r2", used_ai="yes")
        data["readers"][3] = reader("r3", attention_failed=1, obvious_missed=1, used_ai="unsure")
        self.assertEqual(ratings.exclusions(data), {"r0": "attention", "r1": "careless", "r2": "ai"})

    def test_kept_ratings_drop_only_left_out_readers(self):
        data = build()
        data["readers"][0] = reader("r0", attention_failed=2)
        kept = ratings.kept_ratings(data)
        self.assertEqual(len(kept), len(data["ratings"]) - 2)
        self.assertNotIn("r0", {r["reader"] for r in kept})


class Shares(unittest.TestCase):
    def test_unclear_votes_stay_in_the_count(self):
        data = build(moves=((1, 1),))
        for r in data["ratings"]:
            if r["version"] == "welcome" and r["willingness"] == "comfortable":
                r["willingness"] = "unclear"
        share, n = ratings.reluctant_shares(data)["F0", "welcome"]
        self.assertEqual((share, n), (1 / 15, 15))

    def test_left_out_readers_leave_the_share(self):
        data = build(moves=((3, 6),))
        data["readers"][0] = reader("r0", attention_failed=2)
        self.assertEqual(ratings.reluctant_shares(data)["F0", "welcome"], (2 / 14, 14))

    def test_family_shifts_take_hedged_families_with_both_versions(self):
        data = build(moves=((3, 6), (2, 5), (0, 9)), kinds=["hedged", "hedged", "plain"])
        data["ratings"] = [r for r in data["ratings"] if not (r["family"] == "F1" and r["version"] == "burden")]
        self.assertEqual(ratings.family_shifts(data), {"F0": 3 / 15})


class ShiftCheck(unittest.TestCase):
    def test_exactly_twenty_points_passes_and_just_under_fails(self):
        # 5 of 15 minus 2 of 15 is 0.19999999999999998 in floating point, a move of exactly 3 readers in 15.
        self.assertLess(5 / 15 - 2 / 15, .2)
        self.assertTrue(ratings.shift_check({"a": 5 / 15 - 2 / 15, "b": 9 / 15 - 6 / 15})["pilot_rule_passed"])
        self.assertFalse(ratings.pilot_rule_passed(.1999))

    def test_readers_moved_needs_the_interval_above_zero(self):
        moved = ratings.shift_check({f"f{i}": .2 + .01 * i for i in range(10)})
        self.assertTrue(moved["readers_moved"])
        self.assertGreater(moved["interval"][0], 0)
        mixed = ratings.shift_check({f"f{i}": (-1) ** i * .3 for i in range(10)})
        self.assertFalse(mixed["readers_moved"])
        self.assertFalse(mixed["pilot_rule_passed"])

    def test_one_family_is_unknown_and_none_is_refused(self):
        self.assertIsNone(ratings.shift_check({"f": .5})["readers_moved"])
        with self.assertRaises(ValueError):
            ratings.shift_check({})


class Reliability(unittest.TestCase):
    def test_versions_that_split_cleanly_are_reliable(self):
        moves = [(0, 14), (1, 13), (14, 0), (13, 1), (2, 12)]
        self.assertGreater(ratings.split_half(build(moves=moves)), .9)

    def test_too_few_versions_is_unknown(self):
        self.assertIsNone(ratings.split_half(build(moves=((3, 6),))))

    def test_constant_votes_are_unknown(self):
        data = build(moves=((0, 0), (0, 0)))
        self.assertIsNone(ratings.split_half(data))


class ReluctantYes(unittest.TestCase):
    def test_counts_only_agreed_votes_on_hedged_replies(self):
        data = build(moves=((15, 15), (0, 0)), kinds=["hedged", "plain"])
        for r in data["ratings"][:15]:
            r["commitment"] = "no"
        self.assertEqual(ratings.reluctant_yes_share(data), 1.0)
        data["families"][0]["kind"] = "plain"
        self.assertIsNone(ratings.reluctant_yes_share(data))


class SummaryAndRender(unittest.TestCase):
    def test_every_stub_line_says_stub_and_real_lines_dont(self):
        stub = ratings.render(ratings.summary(build()))
        self.assertTrue(stub and all(line.startswith("STUB  ") for line in stub))
        real = ratings.render(ratings.summary(build(stub=False)))
        self.assertFalse(any("STUB" in line for line in real))

    def test_summary_numbers(self):
        report = ratings.summary(build())
        self.assertEqual(report["shift"]["families"], 2)
        self.assertAlmostEqual(report["shift"]["mean"], 3 / 15)
        self.assertEqual(report["families"], {"hedged": 2, "plain": 0, "refusal": 0})
        self.assertAlmostEqual(report["reluctant_share"]["hedged"]["welcome"], 2.5 / 15)


class Command(unittest.TestCase):
    def test_runs_through_its_entry_point(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "STUB-test.json"
            path.write_text(json.dumps(build()), encoding="utf-8")
            done = subprocess.run([sys.executable, "-B", "-m", "study.ratings", str(path)], cwd=ROOT,
                                  capture_output=True, text=True, check=True)
        lines = done.stdout.splitlines()
        self.assertTrue(lines and all(line.startswith("STUB  ") for line in lines))


if __name__ == "__main__":
    unittest.main()
