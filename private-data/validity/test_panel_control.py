"""Exact cross-checks on fictional cases, without data files or model calls."""
from itertools import permutations, product
from statistics import fmean
from types import SimpleNamespace
import unittest

from panel_control import signal


def example(key, group, first):
    return SimpleNamespace(key=key, group=group, options=tuple("ABCDEFGH"),
                           counts=(first, 3 - first, 0, 0, 0, 0, 0, 0))


def prob(a):
    return [a, 1-a, 0, 0, 0, 0, 0, 0]


def direct(row, p):
    return sum(n * sum((v - (i == j))**2 for j, v in enumerate(p))
               for i, n in enumerate(row.counts)) / 3


class PanelControlTest(unittest.TestCase):
    def test_exact_two_groups_plus_singleton(self):
        rows = [example(i, g, k) for i, (g, k) in enumerate(
            [("x", 3), ("x", 2), ("x", 0), ("y", 1), ("y", 3), ("z", 0)])]
        ps = {i: prob(p) for i, p in enumerate((.4, .8, .1, .1, .2, .7))}
        result = signal(rows, ps)
        totals = []
        for a, b in product(permutations((0, 1, 2)), permutations((3, 4))):
            totals.append(fmean(direct(r, ps[k]) for r, k in zip(rows, (*a, *b, 5))))
        self.assertAlmostEqual(result["expected_shuffled_loss"], fmean(totals))
        self.assertAlmostEqual(result["valid_loss"], totals[0])
        self.assertAlmostEqual(result["shuffle_gain"], fmean(totals) - totals[0])
        self.assertAlmostEqual(result["by_emotion"]["A"]["observed"], 9/18)
        self.assertAlmostEqual(result["by_emotion"]["A"]["forecast"], 2.3/6)
        self.assertEqual(list(result["by_emotion"]), list("ABCDEFGH"))

    def test_matching_direction_and_only_subtype_cue(self):
        rows = [example(0, "x", 3), example(1, "x", 0)]
        self.assertEqual(signal(rows, {0: prob(1), 1: prob(0)})["shuffle_gain"], 1)
        self.assertEqual(signal(rows, {0: prob(0), 1: prob(1)})["shuffle_gain"], -1)
        self.assertEqual(signal(rows, {0: prob(1), 1: prob(1)})["shuffle_gain"], 0)
        rows[1].group = "y"
        self.assertEqual(signal(rows, {0: prob(1), 1: prob(0)})["shuffle_gain"], 0)

    def test_tied_top_split_panel_and_missing(self):
        rows = [example(0, "x", 2), example(1, "x", 0), example(2, "x", 1)]
        result = signal(rows, {0: prob(.5), 1: prob(0), 2: None})
        self.assertEqual(result["valid"], 2)
        self.assertEqual(result["invalid"], 1)
        self.assertAlmostEqual(result["reader_agreement"], (1/3 + 1)/2)
        self.assertAlmostEqual(result["forecast_concentration"], .75)
        self.assertAlmostEqual(result["top_forecast"], .75)
        self.assertAlmostEqual(result["top_observed"], .75)
        self.assertAlmostEqual(result["penalized_loss"], 2.5/3)
        self.assertAlmostEqual(result["penalized_shuffle_gain"], result["shuffle_gain"] * 2/3)
        self.assertAlmostEqual(result["penalized_shuffled_loss"] - result["penalized_loss"],
                               result["penalized_shuffle_gain"])

    def test_no_valid_forecasts(self):
        result = signal([example(0, "x", 2)], {0: None})
        self.assertEqual(result["penalized_loss"], 2)
        self.assertEqual(result["penalized_shuffled_loss"], 2)
        self.assertEqual(result["valid_by_subtype"], {"x": 0})
        self.assertIsNone(result["shuffle_gain"])
        self.assertIsNone(result["penalized_shuffle_gain"])
        self.assertIsNone(result["by_emotion"]["A"]["observed"])

    def test_malformed(self):
        x = example(0, "x", 1)
        for ps in ({}, {0: None, 1: None}, {0: [1, 0]}, {0: [0] * 8},
                   {0: prob(True)}, {0: prob(1.5)}, {0: prob(float("nan"))}):
            with self.assertRaises(ValueError):
                signal([x], ps)
        with self.assertRaises(ValueError):
            signal([x, x], {0: None})
        x.counts = (1,) * 8
        with self.assertRaises(ValueError):
            signal([x], {0: None})


if __name__ == "__main__":
    unittest.main()
