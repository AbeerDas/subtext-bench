"""Checks of stats.py on simulated scores with planted truth. No model output or source row
is read."""
import math
import unittest
from random import Random
from statistics import NormalDist, fmean

import grade
import stats
from study_cases import Case


def case(key, group, unit):
    return Case(key, group, unit, {}, "", (), ())


def simulated_lineup(rng, means, strata, units, rows_per_unit=1):
    """Rows and scores for models whose true mean scores are `means`.

    Every row carries a stratum shift and an item difficulty shared by all models, so gaps between
    models are paired, plus noise of each model's own.
    """
    rows, scores = [], {f"model-{i}": {} for i in range(len(means))}
    for s in range(strata):
        shift = rng.gauss(0, .2)
        for u in range(units):
            for j in range(rows_per_unit):
                key = f"{s}-{u}-{j}"
                rows.append(case(key, f"stratum-{s}", f"{s}-{u}"))
                shared = shift + rng.gauss(0, .3)
                for i, mean in enumerate(means):
                    scores[f"model-{i}"][key] = mean + shared + rng.gauss(0, .2)
    return rows, scores


def true_ranks(means):
    return {f"model-{i}": 1 + sum(x < m for x in means) for i, m in enumerate(means)}


class Resampling(unittest.TestCase):
    def test_one_model_reproduces_grade_bootstrap(self):
        rows, scores = simulated_lineup(Random(1), [0, .1], 4, 6, rows_per_unit=2)
        gap = {k: scores["model-0"][k] - scores["model-1"][k] for k in scores["model-0"]}
        boot = stats.resample(rows, {"gap": gap}, draws=2000)
        self.assertEqual(stats.interval(boot["draws"]["gap"]), grade.bootstrap(rows, gap, 2000))
        self.assertAlmostEqual(boot["estimate"]["gap"], fmean(gap.values()))

    def test_models_share_the_redrawn_units(self):
        rows, scores = simulated_lineup(Random(2), [0, .1, .2], 4, 6, rows_per_unit=2)
        gap = {k: scores["model-0"][k] - scores["model-2"][k] for k in scores["model-0"]}
        estimate, values = stats.difference(stats.resample(rows, scores, draws=500), "model-0",
                                            "model-2")
        alone = stats.resample(rows, {"gap": gap}, draws=500)
        self.assertAlmostEqual(estimate, alone["estimate"]["gap"])
        for x, y in zip(values, alone["draws"]["gap"]):
            self.assertAlmostEqual(x, y)

    def test_refuses_incomplete_scores_and_uneven_units(self):
        rows, scores = simulated_lineup(Random(3), [0, .1], 2, 3)
        del scores["model-1"]["0-0-0"]
        with self.assertRaises(ValueError):
            stats.resample(rows, scores, draws=10)
        uneven = rows + [case("extra", "stratum-0", "0-0")]
        with self.assertRaises(ValueError):
            stats.resample(uneven, {"m": {r.key: 0. for r in uneven}}, draws=10)
        with self.assertRaises(ValueError):
            stats.strata(uneven)

    def test_strata_follow_the_groups_of_each_unit(self):
        rows = [case("a", "colleague", "w1"), case("b", "best friend", "w1"),
                case("c", "colleague", "w2"), case("d", "best friend", "w2")]
        layout = stats.strata(rows)
        self.assertEqual(list(layout), [("best friend", "colleague")])
        self.assertEqual([[r.key for r in unit] for unit in layout[("best friend", "colleague")]],
                         [["a", "b"], ["c", "d"]])

    def test_inflate_widens_each_stratum_by_its_factor(self):
        rows, scores = simulated_lineup(Random(4), [0], 1, 4)
        plain = stats.resample(rows, scores, draws=300)
        wide = stats.resample(rows, scores, draws=300, inflate=True)
        centre = plain["estimate"]["model-0"]
        self.assertAlmostEqual(wide["estimate"]["model-0"], centre)
        for x, y in zip(plain["draws"]["model-0"], wide["draws"]["model-0"]):
            self.assertAlmostEqual(y - centre, math.sqrt(4 / 3) * (x - centre))

    @staticmethod
    def planted_gap_rates(inflate, runs=400):
        """Coverage of a planted gap of -.05 and false positives on a tied pair, over `runs`
        simulated lineups with ten pairs per stratum, as Circa has ten per setting."""
        rng, covered, rejected = Random(2026), 0, 0
        for _ in range(runs):
            rows, scores = simulated_lineup(rng, [.3, .35], 10, 10, rows_per_unit=2)
            scores["tied"] = {k: v + .05 for k, v in scores["model-0"].items()}
            boot = stats.resample(rows, scores, draws=300, seed=rng.randrange(10**9),
                                  inflate=inflate)
            low, high = stats.compare(boot, "model-0", "model-1")["interval"]
            covered += low <= -.05 <= high
            rejected += stats.compare(boot, "tied", "model-1")["p"] < .05
        return covered / runs, rejected / runs

    def test_planted_gap_coverage_of_the_plain_bootstrap(self):
        """The plain bootstrap is primary (protocol section 9). Ticket T-010 asks for 93 to 97
        covered runs in 100. At ten units a stratum the plain bootstrap's spread shrinks by
        sqrt(9/10), so its expected coverage is about 93.7%, and 400 runs carry a standard error
        of about 1.2 points. The floor of .92 sits one standard error under that expectation."""
        covered, rejected = self.planted_gap_rates(inflate=False)
        self.assertGreaterEqual(covered, .92)
        self.assertLessEqual(covered, .97)
        self.assertLessEqual(rejected, .08)

    def test_planted_gap_coverage_of_the_inflated_bootstrap(self):
        """The sensitivity row that undoes the shrinkage meets T-010's band of 93 to 97."""
        covered, rejected = self.planted_gap_rates(inflate=True)
        self.assertGreaterEqual(covered, .93)
        self.assertLessEqual(covered, .97)
        self.assertLessEqual(rejected, .08)


class Comparisons(unittest.TestCase):
    def test_interval_reads_grade_order_statistics(self):
        values = list(range(1000))[::-1]
        self.assertEqual(stats.interval(values), [25, 974])
        self.assertEqual(stats.interval(values, .9), [50, 949])

    def test_p_value_by_hand(self):
        self.assertAlmostEqual(stats.p_value([-1] * 10 + [1] * 90), 2 * 11 / 101)
        self.assertAlmostEqual(stats.p_value([1] * 100), 2 / 101)
        self.assertEqual(stats.p_value([0] * 100), 1.)

    def test_difference_and_compare(self):
        boot = dict(estimate={"a": .5, "b": .4}, draws={"a": [.5, .6, .4], "b": [.4, .4, .5]})
        gap, values = stats.difference(boot, "a", "b")
        self.assertAlmostEqual(gap, .1)
        for x, y in zip(values, [.1, .2, -.1]):
            self.assertAlmostEqual(x, y)
        result = stats.compare(boot, "a", "b")
        self.assertEqual((result["a"], result["b"]), ("a", "b"))
        self.assertAlmostEqual(result["p"], 2 * 2 / 4)
        self.assertEqual(result["interval"], sorted(values)[0::2])

    def test_holm_by_hand(self):
        result = stats.holm("circa against yardsticks", {"a": .01, "b": .04, "c": .03})
        self.assertEqual(result["family"], "circa against yardsticks")
        adjusted = {k: v["adjusted"] for k, v in result["tests"].items()}
        self.assertAlmostEqual(adjusted["a"], .03)
        self.assertAlmostEqual(adjusted["c"], .06)
        self.assertAlmostEqual(adjusted["b"], .06)
        self.assertEqual([k for k, v in result["tests"].items() if v["reject"]], ["a"])
        self.assertEqual(stats.holm("one", {"x": .7})["tests"]["x"]["adjusted"], .7)
        for bad in ({}, {"x": 1.5}):
            with self.assertRaises(ValueError):
                stats.holm("bad", bad)

    def test_holm_keeps_familywise_error_on_true_nulls(self):
        rng, families = Random(5), 4000
        wrong = sum(any(t["reject"] for t in stats.holm(
            "nulls", {i: rng.random() for i in range(5)})["tests"].values())
            for _ in range(families))
        self.assertLessEqual(wrong / families, .06)


class Ranks(unittest.TestCase):
    def test_separated_models_get_single_ranks(self):
        rows, scores = simulated_lineup(Random(6), [1., 0., .5], 5, 12)
        result = stats.rank_sets(stats.resample(rows, scores, draws=500))
        self.assertEqual(result["ranks"], {"model-0": [3, 3], "model-1": [1, 1], "model-2": [2, 2]})
        self.assertGreater(result["critical"], NormalDist().inv_cdf(.975))
        for pair in result["pairs"]:
            low, high = pair["interval"]
            self.assertLess(low, pair["estimate"])
            self.assertGreater(high, pair["estimate"])
            self.assertTrue(high < 0 or low > 0)

    def test_near_tied_models_keep_true_ranks(self):
        """Under the plain bootstrap, which is primary, and the inflated sensitivity row."""
        means = [0, 0, .02, .05, .3]
        truth, runs = true_ranks(means), 200
        for inflate in (False, True):
            rng, held = Random(8), 0
            for _ in range(runs):
                rows, scores = simulated_lineup(rng, means, 5, 12)
                boot = stats.resample(rows, scores, draws=300, seed=rng.randrange(10**9),
                                      inflate=inflate)
                ranks = stats.rank_sets(boot)["ranks"]
                held += all(low <= truth[m] <= high for m, (low, high) in ranks.items())
            self.assertGreaterEqual(held / runs, .93, f"inflate={inflate}")

    def test_identical_and_constant_gaps(self):
        # Eighths over 16 units add and divide exactly, so constant gaps stay constant.
        rows = [case(str(i), "group", str(i)) for i in range(16)]
        base = {r.key: int(r.key) % 8 / 8 for r in rows}
        scores = {"same-a": base, "same-b": dict(base),
                  "shifted": {k: v + 1 for k, v in base.items()}}
        result = stats.rank_sets(stats.resample(rows, scores, draws=200))
        self.assertEqual(result["ranks"], {"same-a": [1, 2], "same-b": [1, 2], "shifted": [3, 3]})
        self.assertEqual(result["critical"], 0.)

    def test_chance_best(self):
        boot = dict(estimate={"a": 0, "b": 0}, draws={"a": [0, 1, 0, 0], "b": [1, 0, 0, 2]})
        self.assertEqual(stats.chance_best(boot),
                         dict(descriptive=True, chance={"a": .625, "b": .375}))
        rows, scores = simulated_lineup(Random(9), [0, 1], 2, 10)
        chance = stats.chance_best(stats.resample(rows, scores, draws=200))["chance"]
        self.assertEqual(chance, {"model-0": 1., "model-1": 0.})

    def test_drop_one_reports_moved_ranges(self):
        rows = [case(f"{g}-{u}", g, f"{g}-{u}") for g in ("g0", "g1", "g2") for u in range(20)]
        scores = {"a": {r.key: 0. for r in rows},
                  "b": {r.key: 1. if r.group == "g0" else 0. for r in rows}}
        result = stats.drop_one(rows, scores, lambda r: r.group, draws=100)
        self.assertEqual(result["ranks"], {"a": [1, 1], "b": [2, 2]})
        self.assertEqual(result["dropped"]["g0"]["ranks"], {"a": [1, 2], "b": [1, 2]})
        self.assertEqual({k: v["moved"] for k, v in result["dropped"].items()},
                         {"g0": ["a", "b"], "g1": [], "g2": []})


class Equivalence(unittest.TestCase):
    def test_by_hand(self):
        values = [i / 1000 for i in range(-50, 50)]
        inside = stats.equivalence(values, .1)
        self.assertAlmostEqual(inside["p"], 1 / 101)
        self.assertTrue(inside["equivalent"])
        self.assertEqual(inside["interval"], [-.045, .044])
        outside = stats.equivalence(values, .03)
        self.assertAlmostEqual(outside["p"], 22 / 101)
        self.assertFalse(outside["equivalent"])
        with self.assertRaises(ValueError):
            stats.equivalence(values, 0)

    def test_gap_at_the_margin_is_rarely_called_equivalent(self):
        """Under the plain bootstrap, which is primary, and the inflated sensitivity row."""
        runs = 300
        for inflate in (False, True):
            rng, called = Random(10), 0
            for _ in range(runs):
                rows, scores = simulated_lineup(rng, [.1, 0], 5, 12)
                boot = stats.resample(rows, scores, draws=300, seed=rng.randrange(10**9),
                                      inflate=inflate)
                called += stats.equivalence(stats.difference(boot, "model-0", "model-1")[1],
                                            .1)["equivalent"]
            self.assertLessEqual(called / runs, .08, f"inflate={inflate}")


class Planning(unittest.TestCase):
    def test_minimum_meaningful_difference_by_hand(self):
        first = {"m1": {"a": [.5, .5], "b": [1., 0.]}, "m2": {"a": [.2, .8], "b": [.6, .4]}}
        second = {"m1": {"a": [.7, .3], "b": [1., 0.]}, "m2": {"a": [.2, .8], "b": None}}
        result = stats.minimum_meaningful_difference(first, second)
        self.assertEqual(result["definition"], stats.MINIMUM_MEANINGFUL_DIFFERENCE)
        # m1 moves .2 on each of two options on row a and not at all on row b. m2's row b is
        # unusable in the second asking, so only its unchanged row a counts.
        self.assertAlmostEqual(result["noise"]["m1"], (.04 + .04) / 2 / 2)
        self.assertEqual(result["noise"]["m2"], 0)
        self.assertAlmostEqual(result["instability"], .01)
        self.assertAlmostEqual(result["value"], .02)
        self.assertEqual(stats.minimum_meaningful_difference(first, second, .063)["value"], .063)
        for bad in ({"m1": second["m1"]}, {"m1": {"a": [.5, .5]}, "m2": second["m2"]},
                    {"m1": {"a": [1.], "b": [1., 0.]}, "m2": second["m2"]},
                    {"m1": {"a": None, "b": None}, "m2": second["m2"]}):
            with self.assertRaises(ValueError):
                stats.minimum_meaningful_difference(first, bad)

    def test_power_matches_normal_theory(self):
        pilot = [NormalDist(0, 1).inv_cdf((i + .5) / 2000) for i in range(2000)]
        expected = NormalDist().cdf(.4 * math.sqrt(50) - NormalDist().inv_cdf(.975))
        self.assertAlmostEqual(stats.power(pilot, .4, 50, sims=4000), expected, delta=.03)
        self.assertAlmostEqual(stats.power(pilot, -.4, 50, sims=4000), expected, delta=.03)
        self.assertAlmostEqual(stats.power(pilot, 0, 50, sims=4000), .05, delta=.015)
        self.assertLess(stats.power(pilot, .4, 50, family_size=190, sims=4000), expected - .3)
        with self.assertRaises(ValueError):
            stats.power([1.], .4, 50)

    def test_detectable_gap_is_where_power_reaches_target(self):
        pilot = [NormalDist(0, 1).inv_cdf((i + .5) / 2000) for i in range(2000)]
        gap = stats.detectable_gap(pilot, 50, sims=4000)
        self.assertGreaterEqual(stats.power(pilot, gap + 1e-9, 50, sims=4000), .8)
        self.assertLess(stats.power(pilot, gap - 1e-9, 50, sims=4000), .8)
        theory = (NormalDist().inv_cdf(.975) + NormalDist().inv_cdf(.8)) / math.sqrt(50)
        self.assertAlmostEqual(gap, theory, delta=.03)

    def test_flip_power_from_two_rates(self):
        """T-031's three-in-four chance for 91% against 70% flip rates on 50 fresh flips."""
        flips = [1] * 273 + [-1] * 63 + [0] * 664
        self.assertAlmostEqual(stats.power(flips, .21, 50, sims=4000), .75, delta=.07)


class TwoWay(unittest.TestCase):
    def test_by_hand(self):
        values = {"a": 1., "b": -1., "c": 3., "d": -3.}
        writers = {"a": "w1", "b": "w1", "c": "w2", "d": "w2"}
        situations = {"a": "s1", "b": "s2", "c": "s1", "d": "s2"}
        # Writer sums are 0 and 0, situation sums 4 and -4, rows 1, -1, 3 and -3.
        variance = 0 + 2 * 32 / 16 - 4 / 3 * 20 / 16
        result = stats.two_way_interval(values, writers, situations)
        z = NormalDist().inv_cdf(.975)
        self.assertEqual(result["estimate"], 0)
        self.assertAlmostEqual(result["interval"][1], z * math.sqrt(variance))

    def test_falls_back_to_one_way_when_negative(self):
        values = {"a": 2., "b": -1., "c": -2., "d": 1.}
        writers = {"a": "w1", "b": "w1", "c": "w2", "d": "w2"}
        situations = {"a": "s1", "b": "s2", "c": "s1", "d": "s2"}
        # Writers .25 plus situations 0 minus rows .833 is negative, so the writer variance stands.
        result = stats.two_way_interval(values, writers, situations)
        self.assertAlmostEqual(result["interval"][1], NormalDist().inv_cdf(.975) * math.sqrt(.25))

    def test_crossed_coverage(self):
        rng, runs, covered = Random(11), 400, 0
        for _ in range(runs):
            writer_effect = [rng.gauss(0, .3) for _ in range(120)]
            situation_effect = [rng.gauss(0, .3) for _ in range(40)]
            values, writers, situations = {}, {}, {}
            for w in range(120):
                for j in range(2):
                    s, key = rng.randrange(40), f"{w}-{j}"
                    values[key] = .1 + writer_effect[w] + situation_effect[s] + rng.gauss(0, .3)
                    writers[key], situations[key] = w, s
            low, high = stats.two_way_interval(values, writers, situations)["interval"]
            covered += low <= .1 <= high
        self.assertGreaterEqual(covered / runs, .9)
        self.assertLessEqual(covered / runs, .99)
