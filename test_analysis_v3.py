"""Checks for analysis_v3 on invented aggregates and simulated per-row scores, plus one build on the committed
results. Every model, score and vote in the fixtures below is invented for the test, and the simulated per-row
scores come from fixed patterns or a seeded random number generator. None of it is data."""
import copy
import json
import random
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import analysis_v3 as av

ROOT = Path(__file__).resolve().parent
DRAWS = 400



def view(loss, n, invalid=0):
    return {"n": n, "invalid": invalid, "valid_only": loss, "loss": loss}


def screen(flips, stable, reversals=46, majority=49):
    """A by_screen block shaped like grade.pair_check's, fifty screened pairs on each side."""
    return {"shift": {"complete": 50, "excluded": 0, "reversals": reversals, "both_reversed": flips},
            "stable": {"complete": 50, "excluded": 0, "same_majority": majority, "both_stable": stable}}


def invented_pilot():
    """A pilot file shaped like results/pilot.json with two invented models on every test."""
    sizes = {"pairs": (200, 100, 1000, .875), "contrast": (200, 100, 600, .875), "cei": (300, 300, 900, .875),
             "csc": (256, 128, 1024, .5)}
    tasks = {}
    for task, (rows, units, votes, uniform) in sizes.items():
        direct = {}
        for provider, ident, loss in (("openai", "gpt-4.1-mini-2025-04-14", .6),
                                      ("anthropic", "claude-haiku-4-5-20251001", .5)):
            model = {"views": {"full": view(loss, rows)},
                     "run": {"model": ident, "returned": rows, "failed": 0, "usd": .01}}
            if task == "pairs":
                model["views"].update(answer=view(loss + .2, rows), qa=view(loss + .01, rows))
                model.update(delta=-.2, interval=[-.25, -.15])
            if task == "contrast":
                model["by_screen"] = screen(14 if provider == "openai" else 15, 30)
            if task == "cei":
                model["confidence"] = {"valid": rows, "predicted": .45, "observed": .2}
            direct[provider] = model
        tasks[task] = {"rows": rows, "units": units, "votes": votes, "uniform": uniform, "direct": direct}
    totals = {p: {"cost": .4, "returned": 1944} for p in ("openai", "anthropic")}
    return {"tasks": tasks, "totals": totals}


def invented_references():
    tests = {}
    for task, rows in (("pairs", 200), ("contrast", 200), ("cei", 300), ("csc", 256)):
        refs = [{"key": "even_split", "label": "Even split", "description": "", "loss": .875 if task != "csc" else .5},
                {"key": av.PRIMARY[task], "label": "Primary", "description": "", "loss": .45}]
        if task == "contrast":
            for ref in refs:
                ref["by_screen"] = screen(0, 20)
        tests[task] = {"rows": rows, "references": refs}
    return {"schema": 1, "tests": tests}


def frontier_run(task, label, ident, loss, delta, interval):
    model = {"label": label, "settings": "Effort low", "views": {"full": view(loss, 200)},
             "run": {"model": ident, "returned": 200, "usd": .4}}
    if task == "contrast":
        model["by_screen"] = screen(43, 47)
    key = "word_counter_reply" if task == "pairs" else "half_yes_no"
    return model, {key: {"delta": delta, "interval": interval}}


def invented_runs():
    """A frontier-style shuffled run per test and a fixed-order older run, all invented."""
    runs = []
    for task in ("pairs", "contrast"):
        astra, astra_c = frontier_run(task, "GPT-6.3 Astra", "gpt-6.3-astra", .28, -.16, [-.2, -.12])
        haiku, haiku_c = frontier_run(task, "Claude Haiku 4.5", "claude-haiku-4-5-20251001", .67, .15, [.05, .25])
        runs.append({"id": f"2026-12-18-frontier-{task}", "task": task, "setting_note": "shuffled order",
                     "title": "Frontier", "models": {"astra": astra, "haiku45": haiku},
                     "comparison": {"astra": astra_c, "haiku45": haiku_c}})
    older = {"label": "Claude Opus 4.5", "settings": "Pilot settings, fixed answer order",
             "views": {"full": view(.3, 200)}, "by_screen": screen(32, 42),
             "run": {"model": "claude-opus-4-5-20251101", "returned": 200, "usd": .3}}
    runs.append({"id": "2026-12-18-older-contrast", "task": "contrast", "title": "Older", "models": {"o": older}})
    return runs


def invented_data():
    planned = [av.planned_model(*row) for row in av.FALLBACK_LINEUP]
    return {"pilot": invented_pilot(), "references": invented_references(), "status": {"budget_usd": 100},
            "runs": invented_runs(), "planned": planned, "lineup_source": "fallback", "inputs": {}}


class NumberTests(unittest.TestCase):
    def test_show_drops_the_leading_zero_and_signs_gaps(self):
        self.assertEqual(av.show(.2806), ".281")
        self.assertEqual(av.show(-.1071), "−.107")
        self.assertEqual(av.show(1.0105), "1.010")
        self.assertEqual(av.show(.155, signed=True), "+.155")
        self.assertEqual(av.show(-.0004), ".000")
        self.assertEqual(av.show(152000), "152,000")
        self.assertEqual(av.show_interval([-.206, -.117]), "[−.206, −.117]")
        with self.assertRaises(TypeError):
            av.show(True)

    def test_a_stub_never_carries_a_value_and_a_number_always_does(self):
        entry = av.stub("T-031", "Waits on the subset")
        self.assertTrue(entry["stub"])
        self.assertIsNone(entry["value"])
        self.assertIsNone(entry["display"])
        with self.assertRaises(ValueError):
            av.number(None, "x", "y")
        self.assertFalse(av.number(.5, "x", "y")["stub"])

    def test_put_refuses_a_second_write_but_lets_a_real_number_replace_a_stub(self):
        numbers = {}
        av.put(numbers, "a", av.stub("T-1", "n"))
        with self.assertRaises(KeyError):
            av.put(numbers, "a", av.number(1, "s", "f"))
        av.put(numbers, "a", av.number(1, "s", "f"), replace_stub=True)
        with self.assertRaises(KeyError):
            av.put(numbers, "a", av.number(2, "s", "f"), replace_stub=True)

    def test_interval_number_keeps_both_ends(self):
        entry = av.interval_number((-.2, .1), "s", "f")
        self.assertEqual(entry["value"], [-.2, .1])
        self.assertEqual(entry["display"], "[−.200, .100]")

    def test_every_quoted_number_appears_in_its_source(self):
        for key, value, display, source, field in av.QUOTED:
            text = (ROOT / source).read_text("utf-8").replace("−", "-")
            bare = display.lstrip("+−$").rstrip("%")
            self.assertIn(bare, text, f"{key} quotes {display} from {source}, {field}")
            self.assertAlmostEqual(float(bare.replace(",", "")), abs(value), 9, key)

    def test_stub_list_has_unique_keys_and_names_a_ticket(self):
        keys = [key for key, *_ in av.STUBS]
        self.assertEqual(len(keys), len(set(keys)))
        for key, waits_on, note in av.STUBS:
            self.assertTrue(waits_on and note, key)


class LineupTests(unittest.TestCase):
    TABLE = ("# Protocol\n\n## 5. Lineup\n\n"
             "| Model | Exact id | Route | Class | Thinking | Token cap | Timeout | Group |\n"
             "| --- | --- | --- | --- | --- | ---: | ---: | --- |\n"
             "| Model One | `one-1`, tag digest **STUB** | Ollama | A | Off | 128 | 40 s | Pilot anchor. Runs first |\n"
             "| Model Two | `two-2` | OpenAI | B | Low | 4,096 | 180 s | Frontier, capped |\n\n"
             "| Setting | Where | How | Check |\n| --- | --- | --- | --- |\n| Id | toml | refuses | saved |\n\n"
             "## 6. Scores\n\n| Model | Exact id | Route | Class | Thinking | Token cap | Timeout | Group |\n"
             "| Not this | `three` | x | B | x | 1 | 1 | Frontier |\n")

    def test_lineup_reads_only_section_five_and_the_first_code_span(self):
        models = av.lineup(self.TABLE)
        self.assertEqual([m["id"] for m in models], ["one-1", "two-2"])
        self.assertEqual(models[0]["family"], "anchors")
        self.assertEqual(models[0]["group"], "Pilot anchor")
        self.assertEqual(models[1]["family"], "frontier")
        self.assertEqual(models[1]["waits_on"], "T-040")
        with self.assertRaises(ValueError):
            av.lineup("## 4. Orders\n\nnothing\n\n## 6. Scores\n")

    def test_family_of_reads_the_group_column(self):
        self.assertEqual(av.family_of("Older control. Shuts down 14 January"), "older")
        self.assertEqual(av.family_of("Current mid tier"), "current")

    def test_slug_is_stable_and_drops_years(self):
        self.assertEqual(av.slug("GPT-6.3 Astra"), "gpt-6.3-astra")
        self.assertEqual(av.slug("GPT-2 (2019)"), "gpt-2")
        self.assertEqual(av.slug("Mistral 7B Instruct v0.2 (2023)"), "mistral-7b-instruct-v0.2")

    def test_fallback_lineup_is_used_without_the_protocol_and_matches_the_plan(self):
        planned, source = av.load_lineup(Path(tempfile.gettempdir()) / "no-such-protocol.md")
        self.assertEqual(source, "analysis_v3.FALLBACK_LINEUP")
        tickets = (ROOT / "TICKETS.md").read_text("utf-8")
        for model in planned:
            self.assertIn(model["label"], tickets)

    def test_real_protocol_lineup_when_present(self):
        if not av.PROTOCOL.exists():
            self.skipTest("docs/protocol-v3.md is not in this checkout")
        planned, _ = av.load_lineup()
        self.assertGreaterEqual(len(planned), 20)
        self.assertIn("claude-haiku-4-5-20251001", {m["id"] for m in planned})

    def test_find_matches_by_id_before_label(self):
        planned = [av.planned_model(*row) for row in av.FALLBACK_LINEUP]
        self.assertEqual(av.find(planned, "gemma4:31b", None)["label"], "Gemma 4 31B")
        self.assertEqual(av.find(planned, "", "claude opus 5.5")["id"], "claude-opus-5-5")
        self.assertIsNone(av.find(planned, "gpt-2", "GPT-2 (2019)"))


class ListenerGateTests(unittest.TestCase):
    """Gate G6 under both committed rules, on invented changes. Two of four models in the ticket's rule, both pilot
    models in the follow-up round's."""

    @staticmethod
    def numbers(changes):
        listener = {name: (change, [change - .01, change + .01] if clear else [change - .05, change + .05], "x.json", "f")
                    for name, (change, clear) in changes.items()}
        numbers = {}
        av.listener_numbers(numbers, listener)
        return numbers

    def test_one_of_two_pilot_models_meets_neither_rule(self):
        n = self.numbers({"gpt-4.1-mini": (-.046, True), "claude-haiku-4.5": (-.019, False)})
        self.assertEqual(n["listener.g6_rule"]["value"], "not met")
        self.assertEqual(n["listener.round_rule"]["value"], "not met")

    def test_both_pilot_models_meet_both_rules(self):
        n = self.numbers({"gpt-4.1-mini": (-.046, True), "claude-haiku-4.5": (-.03, True)})
        self.assertEqual(n["listener.g6_rule"]["value"], "met")
        self.assertEqual(n["listener.round_rule"]["value"], "met")

    def test_three_of_four_meets_the_ticket_rule_only(self):
        n = self.numbers({"gpt-4.1-mini": (-.046, True), "claude-haiku-4.5": (-.019, False),
                          "gpt-6.3-astra": (-.254, True), "claude-opus-5.5": (-.134, True)})
        self.assertEqual(n["listener.models_past_rule"]["value"], 3)
        self.assertEqual(n["listener.g6_rule"]["value"], "met")
        self.assertEqual(n["listener.round_rule"]["value"], "not met")

    def test_a_change_of_exactly_02_does_not_pass_the_ticket_rule(self):
        n = self.numbers({"a": (-.02, True), "b": (-.02, True)})
        self.assertEqual(n["listener.models_past_rule"]["value"], 0)


class RunReadingTests(unittest.TestCase):
    def test_order_of_reads_a_stated_order_then_the_notes(self):
        self.assertEqual(av.order_of({"order": "shuffled"}, {}), "shuffled")
        self.assertEqual(av.order_of({"method": "letters", "setting_note": "shuffled"}, {}), "letters")
        self.assertEqual(av.order_of({"id": "x-reverse-cei"}, {}), "reversed")
        self.assertEqual(av.order_of({"setting_note": "shuffled order"}, {"settings": "fixed answer order"}),
                         "shuffled")
        self.assertEqual(av.order_of({"id": "older"}, {"settings": "Pilot settings, fixed answer order"}), "fixed")
        self.assertEqual(av.order_of({"setting_note": "low thinking"}, {}), "fixed")

    def test_run_kind_keeps_arms_and_subsets_out_of_main_tables(self):
        model = {"views": {"full": view(.5, 200)}}
        self.assertEqual(av.run_kind({"id": "2026-12-18-x"}, model, 200), "main")
        self.assertEqual(av.run_kind({"id": "2026-12-18-subset-pairs"}, model, 200), "variant")
        self.assertEqual(av.run_kind({"id": "a", "arm": "repeat"}, model, 200), "variant")
        self.assertEqual(av.run_kind({"id": "a"}, {"views": {"full": view(.5, 50)}}, 200), "variant")
        self.assertEqual(av.run_kind({"id": "a", "method": "letters"}, model, 200), "letters")

    def test_entries_label_pilot_models_by_their_ids(self):
        data = invented_data()
        found = av.entries(data["pilot"], data["runs"], data["planned"])
        pilot = [e for e in found if e["run"] == "pilot" and e["task"] == "pairs"]
        self.assertEqual({e["label"] for e in pilot}, {"GPT-4.1 mini", "Claude Haiku 4.5"})
        self.assertTrue(all(e["order"] == "fixed" and e["kind"] == "main" for e in pilot))
        shuffled = [e for e in found if e["order"] == "shuffled"]
        self.assertEqual({e["slug"] for e in shuffled}, {"gpt-6.3-astra", "claude-haiku-4.5"})

    def test_first_main_keeps_the_earliest_entry(self):
        data = invented_data()
        twin = copy.deepcopy(data["runs"][0])
        twin["id"] = "2026-12-19-frontier-pairs"
        twin["models"]["astra"]["views"]["full"]["loss"] = .9
        found = av.entries(data["pilot"], data["runs"] + [twin], data["planned"])
        picked = av.first_main(found, "pairs", "shuffled")
        self.assertEqual(picked["gpt-6.3-astra"]["model"]["views"]["full"]["loss"], .28)


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.data = invented_data()
        self.built = av.build(self.data, draws=DRAWS)
        self.numbers = self.built["numbers"]

    def test_generic_keys_carry_their_file_and_field(self):
        entry = self.numbers["pairs.shuffled.gpt-6.3-astra.full.loss"]
        self.assertEqual(entry["value"], .28)
        self.assertEqual(entry["source"], "results/runs/2026-12-18-frontier-pairs.json")
        self.assertEqual(entry["field"], "models.astra.views.full.loss")
        self.assertEqual(self.numbers["pairs.fixed.gpt-4.1-mini.full.loss"]["field"],
                         "tasks.pairs.direct.openai.views.full.loss")
        self.assertEqual(self.numbers["pairs.shuffled.gpt-6.3-astra.vs.word_counter_reply"]["display"], "−.160")
        self.assertEqual(self.numbers["contrast.fixed.claude-opus-4.5.flips"]["value"], 32)
        self.assertAlmostEqual(self.numbers["pairs.fixed.gpt-4.1-mini.setting_gain"]["value"], -.01)

    def test_shuffled_stubs_fill_only_what_is_missing(self):
        self.assertFalse(self.numbers["contrast.shuffled.claude-haiku-4.5.flips"]["stub"])
        missing = self.numbers["cei.shuffled.claude-haiku-4.5.full.loss"]
        self.assertTrue(missing["stub"])
        self.assertIn("shuffled reruns", missing["waits_on"])
        self.assertEqual(self.numbers["pairs.shuffled.gpt-6.2-sol.full.loss"]["waits_on"], "T-039")

    def test_order_change_is_real_only_where_both_orders_exist(self):
        change = self.numbers["order_change.pairs.claude-haiku-4.5"]
        self.assertAlmostEqual(change["value"], .67 - .5)
        self.assertEqual(change["display"], "+.170")
        self.assertTrue(self.numbers["order_change.pairs.gpt-4.1-mini"]["stub"])
        self.assertNotIn("order_change.pairs.gpt-6.3-astra", self.numbers)

    def test_no_stub_anywhere_carries_a_value(self):
        for key, entry in self.numbers.items():
            if entry["stub"]:
                self.assertIsNone(entry["value"], key)
                self.assertIsNone(entry["display"], key)
                self.assertTrue(entry["waits_on"], key)
            else:
                self.assertIsNotNone(entry["value"], key)
                self.assertTrue(entry["source"] and entry["field"], key)

    def test_frontier_numbers_and_the_restated_holm_family(self):
        self.assertAlmostEqual(self.numbers["frontier.margin.smallest"]["value"], .16)
        self.assertEqual(self.numbers["frontier.passed"]["value"], 1)
        self.assertEqual(self.numbers["frontier.holm.family_size"]["value"], 2)
        self.assertEqual(self.numbers["frontier.holm.rejected"]["value"], 2)

    def test_approximate_p_reads_a_saved_interval(self):
        self.assertAlmostEqual(av.approximate_p(-.196, [-.392, 0.]), .05, 3)
        with self.assertRaises(ValueError):
            av.approximate_p(.1, [.1, .1])

    def test_pilot_spend_and_planning_numbers(self):
        self.assertEqual(self.numbers["pilot.flips.fewest"]["value"], 14)
        self.assertEqual(self.numbers["pilot.flips.most"]["value"], 15)
        self.assertEqual(self.numbers["pilot.responses"]["value"], 3888)
        self.assertAlmostEqual(self.numbers["spend.in_run_files_usd"]["value"], .8 + 3 * .4 + .4 + .3)
        # The invented data has no shuffled flipped-meaning run for every group, so no planning number is built.
        self.assertFalse(any(k.startswith("planning.") for k in self.numbers))

    def test_softened_numbers_read_any_run_that_carries_them(self):
        run = {"id": "soft", "task": "cei", "models": {}, "shared_rows": 290, "references": {"usual_mix": .854},
               "comparison": {"a": {"label": "GPT-6.3 Astra", "softened_one_weight": .862},
                              "b": {"label": "Claude Opus 5.5", "softened_one_weight": .858}}}
        numbers = {}
        av.softened_numbers(numbers, [run], self.data["planned"])
        self.assertEqual(numbers["cei.fixed.softened.gpt-6.3-astra"]["value"], .862)
        self.assertEqual(numbers["cei.fixed.softened.lowest"]["value"], .858)
        self.assertEqual(numbers["cei.fixed.softened.shared_rows"]["value"], 290)
        self.assertFalse(any(k.startswith("cei.shuffled.softened") for k in numbers))

    def test_results_tables_name_the_order_and_mark_stub_rows(self):
        tables = {t["id"]: t for t in self.built["tables"]}
        shuffled, fixed = tables["T3a"], tables["A1"]
        self.assertIn("Order", shuffled["columns"])
        orders = {row[2] for row in shuffled["rows"] if row[1].startswith("Model")}
        self.assertEqual(orders, {"shuffled"})
        self.assertEqual({row[2] for row in fixed["rows"] if row[1].startswith("Model")}, {"fixed"})
        stubs = [row for row in shuffled["rows"] if row[1] == "Model, stub"]
        self.assertTrue(stubs)
        for row in stubs:
            self.assertEqual(row[7], av.PENDING)
            self.assertFalse(any(re.fullmatch(r"[−+]?\.?\d[\d.,]*", c) for c in row), row)

    def test_markdown_and_csv_keep_every_row(self):
        t = av.table("X", "X. Test", "Caption.", ["a", "b"], [["1", "x|y"], ["2", av.PENDING]])
        self.assertIn("| 1 | x/y |", av.markdown(t))
        self.assertEqual(av.csv_text(t).splitlines(), ["a,b", "1,x|y", f"2,{av.PENDING}"])
        self.assertEqual(t["pending"], 1)
        with self.assertRaises(ValueError):
            av.table("X", "X. Test", "", ["a"], [["1", "2"]])

    def test_cell_shows_pending_for_a_stub(self):
        numbers = {"a": av.stub("T-1", "n"), "b": av.number(.5, "s", "f")}
        self.assertEqual(av.cell(numbers, "a"), av.PENDING)
        self.assertEqual(av.cell(numbers, "b"), ".500")
        self.assertEqual(av.cell(numbers, "c", "none"), "none")

    def test_figures_are_well_formed_and_placeholders_say_stub(self):
        for f in self.built["figures"]:
            ET.fromstring(f["svg"])
            if f["stub"]:
                self.assertIn("STUB", f["svg"])
                self.assertIsNone(f["data"])
        ids = [f["id"] for f in self.built["figures"]]
        self.assertEqual(ids, ["F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "F10"])
        f2 = next(f for f in self.built["figures"] if f["id"] == "F2")
        self.assertTrue(f2["data"]["points"])

    def test_write_marks_placeholder_files_and_refuses_results(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "paper"
            stale = out / "figures" / "f5-score-split.svg"
            stale.parent.mkdir(parents=True)
            stale.write_text("old")
            av.write(self.built, self.data, out)
            self.assertTrue((out / "figures" / "f5-score-split-STUB.svg").exists())
            self.assertFalse(stale.exists())
            self.assertTrue((out / "tables" / "t3a-indirect-answers-shuffled-answer-orders.csv").exists())
            document = json.loads((out / "numbers.json").read_text("utf-8"))
            self.assertEqual(document["numbers"].keys(), self.numbers.keys())
        with self.assertRaises(ValueError):
            av.write(self.built, self.data, av.RESULTS / "paper")

    def test_ticks_are_round(self):
        self.assertEqual(av.ticks(.6, 1.25), [.6, .7, .8, .9, 1.0, 1.1, 1.2])
        self.assertEqual(av.ticks(0, 1), [0, .2, .4, .6, .8, 1.0])

    def test_file_name_and_summary(self):
        self.assertEqual(av.file_name("T3a", "T3a. Indirect answers, shuffled answer orders"),
                         "t3a-indirect-answers-shuffled-answer-orders")
        self.assertEqual(av.file_name("pending", "Pending numbers"), "pending-numbers")
        self.assertIn("STUB numbers marked PENDING", av.summary(self.built))


def simulated_loss_test(seed=7):
    """Simulated per-row losses for a pairs-like test with ten strata, a model planted far better than the
    yardstick and one planted level with it."""
    rng = random.Random(seed)
    rows, scores = [], {"good": {}, "level": {}, "ref:word_counter_reply_blocked": {}, "ref:setting_mix": {}}
    for unit in range(60):
        for half in range(2):
            key = f"u{unit}-{half}"
            rows.append({"key": key, "unit": f"u{unit}", "group": f"s{unit % 10}"})
            base = rng.uniform(.3, .7)
            scores["ref:word_counter_reply_blocked"][key] = base
            scores["ref:setting_mix"][key] = base + .2
            scores["good"][key] = base - .25 + rng.gauss(0, .05)
            scores["level"][key] = base + rng.gauss(0, .05)
    return {"rows": rows, "scores": scores, "strict": copy.deepcopy(scores)}


def flip_values(follow, flips, breaks, stable, shift=0):
    """0 or 1 per pair, following the first `follow` flips and breaking the first `breaks` stable pairs,
    rotated by `shift` so models with the same rates still differ pair by pair."""
    values = {}
    for i in range(flips):
        values[f"f{i}"] = int((i + shift) % flips < follow)
    for i in range(stable):
        values[f"s{i}"] = int((i + shift) % stable < breaks)
    return values


def simulated_flips(frontier, opus, older, anchors, counter=(9, 12), n=60):
    names = {"ref:word_counter_question_reply": counter}
    names.update({f"front{i}": frontier for i in range(4)})
    names["opus45"] = opus
    names.update({f"old{i}": older for i in range(2)})
    names.update({f"anchor{i}": anchors for i in range(4)})
    values = {name: flip_values(rates[0], n, rates[1], n, shift=i) for i, (name, rates) in enumerate(names.items())}
    pairs = [{"key": f"f{i}", "group": "flip"} for i in range(n)] + [{"key": f"s{i}", "group": "stable"}
                                                                     for i in range(n)]
    groups = {"frontier": [f"front{i}" for i in range(4)], "older": ["opus45", "old0", "old1"],
              "anchors": [f"anchor{i}" for i in range(4)], "opus45": "opus45"}
    return {"pairs": pairs, "values": values, "strict": copy.deepcopy(values)}, groups


class VersionThreeTests(unittest.TestCase):
    def test_read_rows_refuses_stubs(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "rows.json"
            path.write_text(json.dumps({"schema": 1, "stub": True, "tests": {}}))
            with self.assertRaises(ValueError):
                av.read_rows(path)
            named = Path(folder) / "STUB-rows.json"
            named.write_text(json.dumps({"schema": 1, "tests": {}}))
            with self.assertRaises(ValueError):
                av.read_rows(named)
            path.write_text(json.dumps({"schema": 1, "tests": {}}))
            self.assertEqual(av.read_rows(path)["tests"], {})

    def test_verdict_words(self):
        self.assertEqual(av.verdict(-.2, True, False, .063), "beats by a meaningful margin")
        self.assertEqual(av.verdict(-.03, True, False, .063), "beats")
        self.assertEqual(av.verdict(.03, True, False, .063), "trails")
        self.assertEqual(av.verdict(-.01, True, True, .063), "beats")
        self.assertEqual(av.verdict(.01, False, True, .063), "no meaningful difference")
        self.assertEqual(av.verdict(.01, False, False, .063), "can't tell")

    def test_loss_test_finds_the_planted_gap_and_not_the_level_one(self):
        result = av.loss_test("pairs", simulated_loss_test(), smallest=.063, draws=DRAWS)
        compared = result["compared"]
        self.assertEqual(compared["good vs ref:word_counter_reply_blocked"]["verdict"],
                         "beats by a meaningful margin")
        self.assertNotIn("beats", compared["level vs ref:word_counter_reply_blocked"]["verdict"])
        self.assertEqual(result["ranks"], {"good": [1, 1], "level": [2, 2]})

    def test_flip_scores_average_to_f_minus_s(self):
        test, _ = simulated_flips((57, 2), (56, 2), (20, 10), (15, 10))
        pairs, scores, counts = av.flip_scores(test["pairs"], test["values"])
        self.assertEqual(counts, {"flip": 60, "stable": 60})
        mean = sum(scores["front0"].values()) / len(pairs)
        self.assertAlmostEqual(mean, 57 / 60 - 2 / 60)
        bad = copy.deepcopy(test)
        bad["values"]["front0"]["f0"] = 2
        with self.assertRaises(ValueError):
            av.flip_scores(bad["pairs"], bad["values"])

    def test_pick_story_follows_the_protocol_order(self):
        none = dict.fromkeys(("S1", "S2", "S3", "S4", "S5"), False)
        a = {**none, "S1": True, "S2": True, "S3": True}
        self.assertEqual(av.pick_story(True, .5, a, False, .1), "A")
        self.assertEqual(av.pick_story(True, .5, {**none, "S1": True}, True, .1), "B")
        # A failed S2 that isn't shown inside the margin is can't tell, so the story is D, never B.
        self.assertEqual(av.pick_story(True, .5, {**none, "S1": True}, False, .1), "D")
        self.assertEqual(av.pick_story(True, .5, {**none, "S1": True, "S2": True}, False, .1), "D")
        # No leg is tested when L fails, so a favourable leg can't pick A or B.
        self.assertEqual(av.pick_story(False, .22, a, False, .1), "D")
        self.assertEqual(av.pick_story(False, .22, {**none, "S1": True}, True, .1), "D")
        self.assertEqual(av.pick_story(False, .05, none, False, .1), "C")
        self.assertEqual(av.pick_story(False, .05, {**none, "S4": True}, False, .1), "C")
        self.assertEqual(av.pick_story(False, .2, none, False, .1), "D")
        # Gate G8 leaves S2 and S3 untested, so neither A nor B.
        self.assertEqual(av.pick_story(True, .5, a, False, .1, settings_split=True), "D")
        self.assertEqual(av.pick_story(True, .5, {**none, "S1": True}, True, .1, settings_split=True), "D")

    def test_flip_test_picks_story_b_when_opus45_keeps_up(self):
        test, groups = simulated_flips((57, 2), (56, 2), (40, 6), (20, 10))
        result = av.flip_test(test, groups, draws=DRAWS)
        self.assertAlmostEqual(result["d"]["front0"], 55 / 60)
        self.assertAlmostEqual(result["counter"], (9 - 12) / 60)
        self.assertTrue(result["lead_passes"])
        self.assertEqual(result["story"], "B")

    def test_flip_test_picks_story_a_when_older_models_fall_behind(self):
        test, groups = simulated_flips((57, 2), (20, 10), (20, 10), (20, 10))
        self.assertEqual(av.flip_test(test, groups, draws=DRAWS)["story"], "A")

    def test_flip_test_shows_futility_only_when_the_interval_clears_the_margin(self):
        small, small_groups = simulated_flips((9, 12), (9, 12), (9, 12), (9, 12), counter=(9, 12))
        result = av.flip_test(small, small_groups, draws=DRAWS)
        self.assertAlmostEqual(result["lead"], 0)
        self.assertFalse(result["lead_passes"])
        self.assertGreater(result["lead_interval"][1], .10)
        self.assertEqual(result["story"], "D")
        same = (60, 80)
        large, groups = simulated_flips(same, same, same, same, counter=same, n=400)
        result = av.flip_test(large, groups, draws=DRAWS)
        self.assertLess(result["lead_interval"][1], .10)
        self.assertEqual(result["story"], "C")

    def test_v3_numbers_replace_the_stubs_they_fill(self):
        built = av.build(invented_data(), draws=DRAWS)
        numbers = built["numbers"]
        self.assertTrue(numbers["lead.L"]["stub"])
        test, groups = simulated_flips((57, 2), (56, 2), (40, 6), (20, 10))
        doc = {"schema": 1, "groups": groups, "anchor": "level",
               "tests": {"pairs": simulated_loss_test(), "flips": test}}
        av.v3_numbers(numbers, doc, "per-row file test", DRAWS)
        self.assertFalse(numbers["lead.L"]["stub"])
        self.assertEqual(numbers["lead.story"]["value"], "B")
        self.assertEqual(numbers["lead.n_flips"]["value"], 60)
        self.assertEqual(numbers["v3.pairs.good.rank_set"]["display"], "1")
        self.assertIn("v3.pairs.good.vs.ref.word_counter_reply_blocked.verdict", numbers)
        self.assertIn("v3.pairs.good.vs.level", numbers)


class CommittedResultsTests(unittest.TestCase):
    """One build on the committed aggregates, which change as runs land, so only invariants are checked."""

    @classmethod
    def setUpClass(cls):
        cls.data = av.load()
        cls.built = av.build(cls.data)

    def test_pilot_numbers_match_the_pilot_file(self):
        pilot = self.data["pilot"]["tasks"]
        self.assertEqual(self.built["numbers"]["pairs.fixed.gpt-4.1-mini.full.loss"]["value"],
                         pilot["pairs"]["direct"]["openai"]["views"]["full"]["loss"])
        self.assertEqual(self.built["numbers"]["data.cei.rows"]["value"], pilot["cei"]["rows"])

    def test_no_stub_has_a_value_and_every_number_has_a_source(self):
        for key, entry in self.built["numbers"].items():
            if entry["stub"]:
                self.assertIsNone(entry["value"], key)
            else:
                self.assertTrue(entry["source"], key)

    def test_planning_power_comes_from_the_shuffled_runs(self):
        numbers = self.built["numbers"]
        power = numbers["planning.S2.power_alone"]
        self.assertEqual(power["kind"], "planning")
        self.assertIn("shuffled", power["source"])
        self.assertGreaterEqual(power["value"], numbers["planning.S2.power"]["value"])

    def test_the_build_writes_nothing_by_itself(self):
        before = sorted(p.name for p in av.RESULTS.rglob("*"))
        av.build(self.data)
        self.assertEqual(sorted(p.name for p in av.RESULTS.rglob("*")), before)

    def test_a_run_landing_later_fills_its_stubs_and_tables(self):
        """An invented shuffled rerun and an invented subset arm dropped into a copy of the results folder."""
        with tempfile.TemporaryDirectory() as folder:
            results = Path(folder) / "results"
            (results / "runs").mkdir(parents=True)
            for path in [*av.RESULTS.glob("*.json"), *(av.RESULTS / "runs").glob("*.json")]:
                (results / path.relative_to(av.RESULTS)).write_bytes(path.read_bytes())
            model = {"label": "GPT-6.2 Sol", "settings": "Effort low", "views": {"full": view(.5, 200)},
                     "run": {"model": "gpt-6.2-sol", "returned": 200, "usd": .01}}
            fixed = {"schema": 1, "id": "2099-01-01-invented-fixed-pairs", "task": "pairs", "title": "Invented",
                     "models": {"sol": model}}
            run = dict(fixed, id="2099-01-02-invented-shuffled-pairs", setting_note="shuffled order",
                       models={"sol": dict(model, views={"full": view(.7, 200)})})
            subset = dict(run, id="2099-01-03-invented-subset-pairs", models={"sol": dict(
                model, views={"full": view(.1, 50)})})
            self.assertTrue(self.built["numbers"]["pairs.shuffled.gpt-6.2-sol.full.loss"]["stub"])
            for doc in (fixed, run, subset):
                (results / "runs" / f"{doc['id']}.json").write_text(json.dumps(doc))
            built = av.build(av.load(results, av.PROTOCOL))
            numbers = built["numbers"]
            self.assertEqual(numbers["pairs.shuffled.gpt-6.2-sol.full.loss"]["value"], .7)
            self.assertAlmostEqual(numbers["order_change.pairs.gpt-6.2-sol"]["value"], .2)
            self.assertIn("variant.2099-01-03-invented-subset-pairs.gpt-6.2-sol.full.loss", numbers)
            t3a = next(t for t in built["tables"] if t["id"] == "T3a")
            self.assertIn(["GPT-6.2 Sol", "Model", "shuffled"], [row[:3] for row in t3a["rows"]])
            self.assertNotIn(["GPT-6.2 Sol", "Model, stub"], [row[:2] for row in t3a["rows"]])

    def test_the_script_runs_from_its_entry_point(self):
        done = subprocess.run([sys.executable, "-B", "analysis_v3.py", "--dry-run"], cwd=ROOT, capture_output=True,
                              text=True, timeout=300)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("STUB numbers marked PENDING", done.stdout)


if __name__ == "__main__":
    unittest.main()
