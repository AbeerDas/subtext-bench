"""Checks of the planning simulation and costs. No network, model or rating from a person."""
import json
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from study import power, stub_ratings
from study.test_ratings import build

ROOT = Path(__file__).resolve().parent.parent


class HalfWidths(unittest.TestCase):
    def test_binomial_widths_match_the_plan(self):
        # docs/new-set-sources.md says one version is known to about 25 points and one family's move to about 36
        # with 15 readers, and one family's move to about 44 with 10.
        self.assertAlmostEqual(power.share_half_width(15), .253, places=3)
        self.assertAlmostEqual(power.shift_half_width(15), .358, places=3)
        self.assertAlmostEqual(power.shift_half_width(10), .438, places=3)
        self.assertLess(power.share_half_width(15, share=.1), power.share_half_width(15))

    def test_mean_move_width_reproduces_the_plans_eight_points(self):
        even = power.Assumptions(welcome_share=.5, mean_shift=0., shift_spread=0.)
        self.assertAlmostEqual(power.mean_shift_half_width(20, 15, even), .080, places=3)
        self.assertAlmostEqual(power.mean_shift_half_width(100, 15, even), .036, places=3)
        self.assertGreater(power.mean_shift_half_width(20, 15, replace(even, shift_spread=.15)), .080)


class PilotRule(unittest.TestCase):
    def test_pass_chance_rises_with_the_true_move(self):
        rates = [power.pilot_pass_rate(m, sims=400) for m in (0., .10, .20, .30, .40)]
        self.assertLess(rates[0], .01)
        self.assertEqual(rates, sorted(rates))
        self.assertGreater(rates[-1], .97)

    def test_a_true_move_at_the_rule_passes_about_half_the_time(self):
        self.assertTrue(.35 < power.pilot_pass_rate(.20, sims=1000) < .65)

    def test_same_seed_same_answer(self):
        self.assertEqual(power.pilot_pass_rate(.2, sims=200, seed=7), power.pilot_pass_rate(.2, sims=200, seed=7))


class Precision(unittest.TestCase):
    def test_the_planned_main_set(self):
        row = power.precision(150, 15, sims=100)
        self.assertEqual((row["hedged_families"], row["versions"], row["ratings"], row["readers"]),
                         (100, 500, 7500, 150))
        planned = power.design_cost("main")
        self.assertAlmostEqual(row["cost_ordinary"], planned["cost_ordinary"])
        self.assertAlmostEqual(row["cost_academic"], planned["cost_academic"])
        self.assertTrue(row["meets_reader_floor"])
        self.assertFalse(power.precision(150, 5, sims=20)["meets_reader_floor"])

    def test_more_readers_and_families_sharpen_the_estimates(self):
        few, many = power.precision(100, 5, sims=300), power.precision(200, 30, sims=300)
        self.assertGreater(few["mean_shift_half_width"], many["mean_shift_half_width"])
        for gap in ("0.05", "0.10"):
            self.assertLess(few["shortfall_power"][gap], many["shortfall_power"][gap])

    def test_no_shortfall_is_rarely_caught(self):
        row = power.precision(150, 15, shortfalls=(0.,), sims=400)
        self.assertLess(row["shortfall_power"]["0.00"], .06)

    def test_no_move_rarely_passes_the_readers_moved_check(self):
        # A welcome share of one half keeps the 2% and 98% limits from nudging a zero move either way.
        flat = power.Assumptions(welcome_share=.5, mean_shift=0.)
        self.assertLess(power.precision(150, 15, flat, sims=400)["readers_moved_power"], .06)


class Costs(unittest.TestCase):
    def test_session_minutes_match_the_plan(self):
        self.assertAlmostEqual(power.session_minutes(50), 33.17, places=2)
        self.assertAlmostEqual(power.session_minutes(20, reasons=5), 20.67, places=2)

    def test_reward_rounds_up_to_the_cent(self):
        self.assertEqual(power.reward(50), 6.64)
        self.assertEqual(power.reward(20, reasons=5), 4.14)
        self.assertGreaterEqual(power.reward(50) / (power.session_minutes(50) / 60), power.RATE_USD_PER_HOUR)

    def test_cost_adds_buffer_and_fee(self):
        base = 150 * power.session_minutes(50) / 60 * 12
        self.assertAlmostEqual(power.cost(150, 50, buffer=.15), base * 1.15 * 1.42857)
        self.assertAlmostEqual(power.cost(150, 50, buffer=.15, academic=True), base * 1.15 * 4 / 3)

    def test_design_costs_are_within_ten_dollars_of_the_plan(self):
        pilot, main = power.design_cost("pilot"), power.design_cost("main")
        self.assertEqual((pilot["readers"], pilot["ratings"], main["readers"], main["ratings"]), (45, 900, 150, 7500))
        for got, planned in ((pilot["cost_ordinary"], 270), (pilot["cost_academic"], 250),
                             (main["cost_ordinary"], 1640), (main["cost_academic"], 1530)):
            self.assertLess(abs(got - planned), 10)


class Estimate(unittest.TestCase):
    def test_reads_moves_and_carries_the_stub_flag(self):
        assumed = power.estimate(build(moves=((3, 6), (3, 9))))
        self.assertAlmostEqual(assumed.welcome_share, .2)
        self.assertAlmostEqual(assumed.mean_shift, 4.5 / 15)
        self.assertTrue(assumed.stub)
        self.assertFalse(power.estimate(build(stub=False)).stub)
        self.assertEqual(assumed.model_spread, power.Assumptions().model_spread)

    def test_spread_is_floored_at_zero_when_noise_explains_it(self):
        self.assertEqual(power.estimate(build(moves=((3, 6), (3, 6)))).shift_spread, 0.)

    def test_one_family_is_refused(self):
        with self.assertRaises(ValueError):
            power.estimate(build(moves=((3, 6),)))

    def test_recovers_roughly_the_stub_generators_move(self):
        assumed = power.estimate(stub_ratings.generate("main"))
        self.assertTrue(.2 < assumed.mean_shift < .45)


class ReportAndRender(unittest.TestCase):
    def test_stub_inputs_mark_every_line(self):
        numbers = power.report(sims=20)
        lines = power.render(numbers)
        self.assertTrue(numbers["stub"])
        self.assertTrue(all(line.startswith("STUB") for line in lines))
        self.assertEqual(len(numbers["main"]), len(power.FAMILY_COUNTS) * len(power.READER_COUNTS))
        self.assertEqual(list(numbers["pilot"]["pass_rate"]), [f"{m:.2f}" for m in power.PILOT_MOVES])

    def test_measured_inputs_from_a_real_file_drop_the_mark(self):
        lines = power.render(power.report(replace(power.Assumptions(), stub=False, source="pilot"), sims=20))
        self.assertFalse(any("STUB" in line for line in lines))


class Command(unittest.TestCase):
    def run_module(self, *args):
        return subprocess.run([sys.executable, "-B", "-m", "study.power", *args], cwd=ROOT,
                              capture_output=True, text=True, check=True).stdout

    def test_default_and_json(self):
        text = self.run_module("--sims", "5")
        self.assertTrue(all(line.startswith("STUB") for line in text.splitlines()))
        self.assertTrue(json.loads(self.run_module("--sims", "5", "--json"))["stub"])

    def test_from_a_stub_file_stays_stub(self):
        with tempfile.TemporaryDirectory() as folder:
            path = stub_ratings.write(stub_ratings.generate(), Path(folder) / "STUB-pilot.json")
            numbers = json.loads(self.run_module("--sims", "5", "--json", "--from", str(path)))
        self.assertTrue(numbers["stub"])
        self.assertEqual(numbers["inputs"]["source"], "STUB-pilot.json")


if __name__ == "__main__":
    unittest.main()
