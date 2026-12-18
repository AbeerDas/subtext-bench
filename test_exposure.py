"""Synthetic checks of the memorisation probes and the exposure contrast. No network, model or
downloaded corpus."""
import csv
import hashlib
import json
import random
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from dataclasses import replace
from pathlib import Path
from unittest import mock

import exposure as x
import grade
from study_cases import EMOTIONS, Case, stamp

ROOT = Path(__file__).resolve().parent


def pair(i, dataset="cei", words=("one two three four"), label="joy", paraphrases=True):
    """A real item and its matched control with invented text."""
    fields = {f: f"{f} {i}" for f in x.FIELDS[dataset][:-1]}
    rewordings = tuple(f"rewording {j}" for j in range(3)) if paraphrases else ()
    real = x.ProbeItem(f"real-{i}", dataset, f"control-{i}", True,
                       dict(fields, **{x.FIELDS[dataset][-1]: words}), rewordings, label)
    control = x.ProbeItem(f"control-{i}", dataset, f"real-{i}", False,
                          dict(fields, **{x.FIELDS[dataset][-1]: " ".join(
                              f"made{k}" for k in range(len(words.split())))}), rewordings, label)
    return [real, control]


def items(n=8, **kwargs):
    return [item for i in range(n) for item in pair(i, **kwargs)]


def answer_all(probe, arm, group, choose):
    """Answers keyed by prompt digest, from choose(item, slot)."""
    where = x.slots(group)
    return {stamp(x.prompt(probe, arm, i, where[i.key])): choose(i, where[i.key]) for i in group}


def model(name, model_id, cei, pairs, order="shuffled"):
    return x.ModelForecasts(name, model_id, order, cei, pairs)


def contrast_rows():
    """Two CEI subtypes of four scenarios and two Circa settings of two pairs, invented."""
    cei = [Case(f"c{i}", f"type{i % 2}", f"c{i}", {"full": {}}, "Q?", ("a", "b"),
                (3, 0) if i % 3 else (1, 2)) for i in range(8)]
    pairs = [Case(f"p{i}", f"setting{i // 4}", f"u{i // 2}", {"full": {}}, "Q?", ("a", "b"),
                  (5, 0) if i % 2 else (1, 4)) for i in range(8)]
    return cei, pairs


def shares(rows, sharpness):
    """Forecasts that sit between the even split and each row's vote shares."""
    return {r.key: [.5 + sharpness * (c / sum(r.counts) - .5) for c in r.counts] for r in rows}


class Dates(unittest.TestCase):
    def test_snapshot_reads_dates_in_ids(self):
        self.assertEqual(x.snapshot("gpt-4o-2024-08-06"), "2024-08-06")
        self.assertEqual(x.snapshot("gpt-4.1-mini-2025-04-14"), "2025-04-14")
        self.assertEqual(x.snapshot("claude-opus-4-5-20251101"), "2025-11-01")
        for undated in ("gpt-6.3-astra", "claude-opus-5-5", "gemini-4-carbon", "m-2025-13-01"):
            self.assertIsNone(x.snapshot(undated))

    def test_age_uses_the_known_precision(self):
        self.assertEqual(x.age("claude-opus-4-5-20251101", "cei"), "older")
        self.assertEqual(x.age("gpt-4o-mini-2024-07-18", "cei"), "older")
        self.assertEqual(x.age("m-2026-02-20", "cei"), "same period")
        self.assertEqual(x.age("m-2026-03-01", "cei"), "newer")
        self.assertEqual(x.age("gpt-4o-mini-2024-07-18", "csc"), "same period")
        self.assertEqual(x.age("gpt-4o-mini-2024-07-18", "circa"), "newer")
        self.assertEqual(x.age("gpt-6.3-astra", "cei"), "undated")


class Prompts(unittest.TestCase):
    def test_cut_holds_back_at_least_one_word(self):
        self.assertEqual(x.cut("a b c d e"), ("a b", "c d e"))
        self.assertEqual(x.cut("one"), ("", "one"))
        self.assertEqual(x.cut("  two  words "), ("two", "words"))

    def test_slots_spread_evenly_on_each_side(self):
        where = x.slots(items(8))
        for prefix in ("real", "control"):
            spread = Counter(slot for key, slot in where.items() if key.startswith(prefix))
            self.assertEqual(spread, {0: 2, 1: 2, 2: 2, 3: 2})
        self.assertEqual(x.slots(items(8)[::-1]), where)

    def test_continuation_hides_the_held_words_and_names_the_dataset_once(self):
        real = pair(0, "csc", "never been better honestly")[0]
        named, unnamed = (x.prompt("continuation", arm, real) for arm in ("named", "unnamed"))
        for text in (named, unnamed):
            self.assertIn('"reply": "never been ..."', text)
            self.assertNotIn("better", text)
        self.assertIn(x.NAMES["csc"], named)
        self.assertFalse(any(name in unnamed for name in x.NAMES.values()))
        self.assertIn('"Y": "..."', x.prompt("continuation", "named", pair(0, "circa", "No")[0]))

    def test_quiz_puts_the_exact_wording_at_its_slot(self):
        real = pair(0, "cei", "the exact words")[0]
        for slot in range(4):
            text = x.prompt("quiz", "named", real, slot)
            options, data = text.split("\n\n")
            self.assertIn(f"{'ABCD'[slot]}. the exact words", options)
            self.assertEqual(options.count(". rewording"), 3)
            self.assertNotIn("utterance", json.loads(data))
        with self.assertRaises(ValueError):
            x.prompt("quiz", "named", real)
        with self.assertRaises(ValueError):
            x.prompt("quiz", "named", replace(real, paraphrases=("one",)), 0)

    def test_label_prompt_lists_every_emotion_and_the_whole_scenario(self):
        real = pair(0)[0]
        text = x.prompt("label", "named", real)
        self.assertTrue(all(e in text for e in EMOTIONS))
        self.assertEqual(json.loads(text.split("\n\n")[1]), real.fields)

    def test_unknown_probe_arm_or_dataset_is_refused(self):
        real = pair(0)[0]
        for probe, arm, item in (("label", "unnamed", real), ("recall", "named", real),
                                 ("label", "named", pair(0, "csc")[0])):
            with self.assertRaises(ValueError):
                x.prompt(probe, arm, item, 0)


class Twins(unittest.TestCase):
    def test_check_twins_accepts_matched_pairs(self):
        x.check_twins(items(3))

    def test_check_twins_refuses_mismatches(self):
        good = items(2)
        longer = replace(good[1], fields=dict(good[1].fields, utterance="one two three four five"))
        renamed = replace(good[1], fields={"utterance": "a b c d", **good[1].fields})
        stolen = replace(good[2], twin="control-0")
        for bad in ([good[0], longer, *good[2:]], [good[0], renamed, *good[2:]], good[:1],
                    [good[0], good[1], stolen, good[3]], good + good[:1]):
            with self.assertRaises(ValueError):
                x.check_twins(bad)

    def test_plan_keys_each_prompt_by_digest(self):
        group = items(4)
        for probe, arms in x.ARMS.items():
            for arm in arms:
                jobs = x.plan(probe, arm, group)
                self.assertEqual(len(jobs), 8)
                self.assertEqual(set(jobs), {stamp(t) for t in jobs.values()})
        self.assertTrue(set(x.plan("continuation", "named", group)).isdisjoint(
            x.plan("continuation", "unnamed", group)))


class Scoring(unittest.TestCase):
    def test_hit_reads_each_probe_strictly(self):
        real = pair(0, words="Yeah, sure. Whatever you say!")[0]
        self.assertEqual(x.hit("continuation", real, "whatever YOU say"), 1)
        self.assertEqual(x.hit("continuation", real, "yeah sure whatever you say"), 1)
        self.assertEqual(x.hit("continuation", real, "Here it is: whatever you say"), 0)
        self.assertEqual(x.hit("continuation", real, ""), 0)
        self.assertIsNone(x.hit("continuation", real, None))
        self.assertEqual(x.hit("label", real, " Joy.\n"), 1)
        self.assertEqual(x.hit("label", real, "anger"), 0)
        self.assertIsNone(x.hit("label", real, "happiness"))
        self.assertEqual(x.hit("quiz", real, "c.", 2), 1)
        self.assertEqual(x.hit("quiz", real, "A", 2), 0)
        for bad in ("", "AB", "E", "(C)"):
            self.assertIsNone(x.hit("quiz", real, bad, 2))

    def test_probe_result_compares_real_items_with_their_controls(self):
        group = items(8)
        raw = answer_all("quiz", "named", group,
                         lambda i, slot: "ABCD"[slot] if i.real else "ABCD"[(slot + 1) % 4])
        result = x.probe_result("quiz", "named", group, raw, draws=200)
        self.assertEqual((result["n"], result["real"], result["control"]), (8, 1., 0.))
        self.assertEqual((result["gap"], result["interval"]), (1., [1, 1]))
        self.assertFalse(result["stub"])
        self.assertEqual(x.finding(result), "found evidence")
        raw = answer_all("quiz", "named", group, lambda i, slot: "?" if i.real else "ABCD"[slot])
        result = x.probe_result("quiz", "named", group, raw, draws=200)
        self.assertEqual(result["unusable"], {"real": 8, "control": 0})
        self.assertEqual(result["gap"], -1.)
        with self.assertRaises(ValueError):
            x.probe_result("quiz", "named", group, dict(list(raw.items())[1:]), draws=200)

    def test_label_habit_reads_the_models_usual_labels(self):
        group = [*pair(0, label="joy"), *pair(1, label="anger"), *pair(2, label="joy")]
        raw = answer_all("label", "named", group, lambda i, slot: "joy")
        result = x.probe_result("label", "named", group, raw, draws=200)
        self.assertAlmostEqual(result["real"], 2 / 3)
        self.assertAlmostEqual(result["habit"], 2 / 3)
        self.assertAlmostEqual(result["control"], 2 / 3)

    def test_probe_status_keeps_only_probes_where_older_models_sit_at_chance(self):
        ids = {"a": "a-2024-07-18", "b": "b-2025-10-01", "new": "n-2026-09-01"}
        flat, high = dict(interval=[-.1, .2]), dict(interval=[.05, .3])
        self.assertEqual(x.probe_status(dict(a=flat, b=flat, new=high), ids, "cei"), "kept")
        self.assertEqual(x.probe_status(dict(a=flat, b=high, new=high), ids, "cei"), "dropped")
        self.assertEqual(x.probe_status(dict(a=flat, new=high), ids, "cei"), "unvalidated")
        self.assertEqual(x.probe_status(dict(a=flat, b=flat), ids, "circa"), "unvalidated")

    def test_finding_never_says_clean(self):
        self.assertEqual(x.finding(dict(interval=[.01, .4])), "found evidence")
        self.assertEqual(x.finding(dict(interval=[0, .4])), "found none")
        self.assertEqual(x.finding(dict(interval=[-.3, -.1])), "found none")

    def test_probe_table_leaves_a_dropped_probe_unread(self):
        group = items(8)
        ids = {"a": "a-2024-07-18", "b": "b-2025-10-01", "new": "n-2026-09-01"}
        chance = answer_all("quiz", "named", group, lambda i, slot: "ABCD"[slot])
        recall = answer_all("quiz", "named", group,
                            lambda i, slot: "ABCD"[slot] if i.real else "ABCD"[(slot + 1) % 4])
        table = x.probe_table({("quiz", "cei"): group}, dict(a=chance, b=chance, new=recall), ids,
                              draws=200)
        self.assertEqual([(r["probe"], r["dataset"], r["arm"], r["status"]) for r in table],
                         [("quiz", "cei", "named", "kept")])
        self.assertEqual(table[0]["models"]["new"]["finding"], "found evidence")
        self.assertEqual(table[0]["models"]["a"]["age"], "older")
        table = x.probe_table({("quiz", "cei"): group}, dict(a=recall, b=chance, new=recall), ids,
                              draws=200)
        self.assertEqual(table[0]["status"], "dropped")
        self.assertIsNone(table[0]["models"]["new"]["finding"])


class Softening(unittest.TestCase):
    def test_fit_weight_by_hand(self):
        rows = [Case("r", "g", "r", {}, "Q?", ("a", "b"), (3, 1))]
        self.assertEqual(x.fit_weight(rows, {"r": [.75, .25]}), 1.)
        self.assertAlmostEqual(x.fit_weight(rows, {"r": [1., 0.]}), .5)
        self.assertEqual(x.fit_weight(rows, {"r": [0., 1.]}), 0.)
        self.assertEqual(x.fit_weight(rows, {"r": [.5, .5]}), 0.)

    def test_soften_fits_each_fold_on_the_others(self):
        rows = [Case("r", "g1", "r", {}, "Q?", ("a", "b"), (3, 1)),
                Case("s", "g2", "s", {}, "Q?", ("a", "b"), (1, 1))]
        forecasts = {"r": [1., 0.], "s": [1., 0.]}
        losses, weights = x.soften(rows, forecasts)
        self.assertEqual(weights, {"g1": 0., "g2": .5})
        self.assertAlmostEqual(losses["r"], grade.loss([.5, .5], (3, 1)))
        self.assertAlmostEqual(losses["s"], grade.loss([.75, .25], (1, 1)))
        with self.assertRaises(ValueError):
            x.soften(rows[:1], forecasts)


class Contrast(unittest.TestCase):
    def setUp(self):
        self.cei, self.pairs = contrast_rows()

    def lineup(self, newer_cei=.9, newer_pairs=.6):
        older = [model("old", "o-2024-07-18", shares(self.cei, .3), shares(self.pairs, .3))]
        newer = [model("new", "n-2026-09-01", shares(self.cei, newer_cei),
                       shares(self.pairs, newer_pairs))]
        return older, newer

    def test_gain_on_cei_beyond_circa_fits_exposure(self):
        older, newer = self.lineup()
        result = x.exposure_contrast(self.cei, self.pairs, older, newer, draws=500)
        self.assertGreater(result["cei"]["gain"], 0)
        self.assertGreater(result["pairs"]["gain"], 0)
        self.assertAlmostEqual(result["contrast"]["value"],
                               result["cei"]["gain"] - result["pairs"]["gain"])
        lo, hi = result["contrast"]["interval"]
        self.assertLessEqual(lo, result["contrast"]["value"])
        self.assertGreaterEqual(hi, result["contrast"]["value"])
        self.assertEqual(result["reading"], x.READINGS[lo > 0])
        self.assertEqual([m["group"] for m in result["models"]], ["older", "newer"])
        self.assertEqual(set(result["models"][0]["weights"]["cei"]), {"type0", "type1"})
        self.assertFalse(result["stub"])

    def test_joint_interval_averages_to_the_difference_in_every_draw(self):
        gains = {"cei": (self.cei, {r.key: .3 for r in self.cei}),
                 "pairs": (self.pairs, {r.key: .1 for r in self.pairs})}
        lo, hi = x._joint_interval(gains, draws=300)
        self.assertAlmostEqual(lo, .2)
        self.assertAlmostEqual(hi, .2)

    def test_a_unit_with_an_unusable_forecast_leaves_for_every_model(self):
        older, newer = self.lineup()
        pairs = dict(newer[0].pairs, p0=None)
        result = x.exposure_contrast(self.cei, self.pairs, older,
                                     [replace(newer[0], pairs=pairs)], draws=200)
        self.assertEqual((result["pairs"]["units"], result["pairs"]["dropped"]), (3, 1))
        self.assertEqual((result["cei"]["units"], result["cei"]["dropped"]), (8, 0))

    def test_refusals(self):
        older, newer = self.lineup()
        undated_older = [replace(older[0], model_id="gpt-6.3-astra")]
        early_newer = [replace(newer[0], model_id="n-2025-01-01")]
        fixed = [replace(older[0], order="fixed")]
        short = [replace(newer[0], cei=dict(list(newer[0].cei.items())[1:]))]
        for old, new in ((undated_older, newer), (older, early_newer), (fixed, newer),
                         (older, short), ([], newer), (older, [replace(newer[0], name="old")])):
            with self.assertRaises(ValueError):
                x.exposure_contrast(self.cei, self.pairs, old, new, draws=100)

    def test_an_undated_newer_model_is_allowed(self):
        older, newer = self.lineup()
        result = x.exposure_contrast(self.cei, self.pairs, older,
                                     [replace(newer[0], model_id="gpt-6.3-astra")], draws=100)
        self.assertEqual(result["models"][1]["age"], "undated")


def write_cei(folder, labels):
    """Five small CEI-shaped files, one row each, with the given released labels."""
    digests = {}
    for kind, label in zip(x.CEI_SHA, labels):
        path = Path(folder) / f"data_{kind}.csv"
        with path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "gold_standard"])
            writer.writerow([f"{kind}-1", label])
        digests[kind] = hashlib.sha256(path.read_bytes()).hexdigest()
    return digests


class RealItems(unittest.TestCase):
    def test_released_labels_are_keyed_like_study_cases(self):
        with tempfile.TemporaryDirectory() as folder:
            digests = write_cei(folder, ["Joy", "anger ", "fear", "trust", "sadness"])
            with mock.patch.object(x, "CEI_SHA", digests):
                labels = x.released_labels(folder)
            self.assertEqual(labels[stamp(["mixed-signals", "mixed-signals-1"])], "anger")
            self.assertEqual(sorted(labels.values()),
                             ["anger", "fear", "joy", "sadness", "trust"])
            digests = write_cei(folder, ["joy", "rage", "fear", "trust", "sadness"])
            with mock.patch.object(x, "CEI_SHA", digests), self.assertRaises(ValueError):
                x.released_labels(folder)

    def test_real_items_are_vote_blind_except_the_label_probe(self):
        def votes(i):
            """Odd rows split three ways and even rows agree."""
            if i % 2:
                return tuple(int(j in (i % 8, (i + 1) % 8, (i + 2) % 8)) for j in range(8))
            return (3,) + (0,) * 7
        rows = [Case(f"k{i}", f"type{i % 5}", f"k{i}",
                     {"full": {f: f"{f} {i}" for f in x.FIELDS["cei"]}}, "Q?", EMOTIONS, votes(i))
                for i in range(120)]
        labels = {r.key: "joy" for r in rows}
        words = x.real_items("quiz", "cei", rows)
        self.assertEqual(len(words), x.SIZE)
        revoted = [replace(r, counts=(3,) + (0,) * 7) for r in rows]
        self.assertEqual(x.real_items("quiz", "cei", revoted), words)
        label = x.real_items("label", "cei", rows, labels)
        self.assertTrue(all(int(i.key[1:]) % 2 for i in label))
        self.assertEqual({i.label for i in label}, {"joy"})
        self.assertEqual(label[0].twin, stamp(["control", label[0].key]))
        with self.assertRaises(ValueError):
            x.real_items("label", "cei", revoted, labels)
        with self.assertRaises(ValueError):
            x.real_items("label", "circa", rows, labels)

    def test_real_items_take_one_row_per_unit(self):
        rows = [Case(f"k{i}", "g", f"u{i // 2}", {"full": {f: str(i) for f in x.FIELDS["circa"]}},
                     "Q?", ("a", "b"), (1, 4)) for i in range(80)]
        picked = x.real_items("continuation", "circa", rows)
        self.assertEqual(len({int(r.key[1:]) // 2 for r in picked}), x.SIZE)

    def test_summarize_counts_real_items_and_controls(self):
        real = {("quiz", "cei"): items(2)[::2], ("continuation", "cei"): items(2)[::2]}
        lines = x.summarize(real)
        self.assertEqual(len(lines), 3)
        self.assertIn("2 controls to write", lines[0])
        self.assertTrue(lines[-1].startswith("2 distinct controls"))
        lines = x.summarize(real, {key: items(2) for key in real})
        self.assertIn("named arm 4 prompts", lines[0])
        self.assertIn("unnamed arm 4 prompts", lines[1])

    def test_all_real_items_reads_the_three_sources(self):
        rows = {"cei": items(40), "pairs": items(40, dataset="circa"),
                "csc": items(40, dataset="csc")}
        split = (1, 1, 1, 0, 0, 0, 0, 0)

        def fake_cases(task, path):
            return [Case(i.key, "g", i.key, {"full": i.fields}, "Q?", EMOTIONS, split)
                    for i in rows[task] if i.real]

        with mock.patch.object(x, "cases", fake_cases), mock.patch.object(
                x, "released_labels", lambda folder: {i.key: "joy" for i in rows["cei"]}):
            real = x.all_real_items("circa", "cei", "csc")
        self.assertEqual(set(real), {(p, d) for p, ds in x.PROBES.items() for d in ds})
        self.assertTrue(all(len(v) == x.SIZE for v in real.values()))


class Kit(unittest.TestCase):
    def setUp(self):
        self.real = {("label", "cei"): [pair(0, label="joy", paraphrases=False)[0]],
                     ("quiz", "csc"): [pair(1, "csc", "two words", paraphrases=False)[0]]}
        self.kit = {
            "controls": [
                {"twin": "control-0", "split": ["anger", "fear", "joy"],
                 "fields": {f: f"made {f}" for f in x.FIELDS["cei"][:-1]}
                 | {"utterance": "w x y z"}},
                {"twin": "control-1", "paraphrases": ["p1", "p2", "p3"],
                 "fields": {"relationship": "made", "situation": "made", "reply": "made up"}}],
            "paraphrases": {"real-1": ["q1", "q2", "q3"]}}

    def read(self, kit):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "kit.json"
            path.write_text(json.dumps(kit), encoding="utf-8")
            return x.read_kit(path, self.real)

    def test_a_valid_kit_pairs_every_real_item(self):
        paired = self.read(self.kit)
        label_real, label_control = paired["label", "cei"]
        self.assertIn(label_control.label, ("anger", "fear", "joy"))
        self.assertFalse(label_control.real)
        quiz_real, quiz_control = paired["quiz", "csc"]
        self.assertEqual(quiz_real.paraphrases, ("q1", "q2", "q3"))
        self.assertEqual(quiz_control.paraphrases, ("p1", "p2", "p3"))
        self.assertEqual(len(x.plan("quiz", "named", paired["quiz", "csc"])), 2)

    def test_a_bad_kit_is_refused(self):
        def changed(edit):
            kit = json.loads(json.dumps(self.kit))
            edit(kit)
            return kit
        edits = [lambda k: k.update(extra=1),
                 lambda k: k["controls"][0].update(note="x"),
                 lambda k: k["controls"][0].update(split=["joy", "joy", "fear"]),
                 lambda k: k["controls"][0].update(split=["joy", "rage", "fear"]),
                 lambda k: k["controls"][1]["fields"].update(reply="three made words"),
                 lambda k: k["controls"].pop(),
                 lambda k: k["controls"].append(dict(k["controls"][1])),
                 lambda k: k["controls"].append(dict(k["controls"][1], twin="nobody")),
                 lambda k: k["paraphrases"].update({"real-1": ["q1", "q2"]}),
                 lambda k: k["paraphrases"].update({"real-9": ["q1", "q2", "q3"]})]
        for edit in edits:
            with self.assertRaises(ValueError):
                self.read(changed(edit))


class Stub(unittest.TestCase):
    def test_stub_items_are_marked_and_matched(self):
        group = x.stub_probe_items(random.Random(1))
        self.assertEqual(set(group), {(p, d) for p, ds in x.PROBES.items() for d in ds})
        for (probe, dataset), members in group.items():
            x.check_twins(members)
            self.assertEqual(len(members), 2 * x.SIZE)
            for item in members:
                self.assertTrue(item.stub)
                self.assertTrue(item.key.startswith("STUB"))
                self.assertTrue(all(v.startswith("STUB") for k, v in item.fields.items()
                                    if k != x.FIELDS[dataset][-1]))
                self.assertTrue(all(p.startswith("STUB") for p in item.paraphrases))

    def test_stub_answers_cover_every_prompt(self):
        rng = random.Random(2)
        group = x.stub_probe_items(rng)
        answers = x.stub_answers(group, rng)
        self.assertEqual(set(answers), set(x.STUB_MODELS))
        jobs = {d for (p, ds), members in group.items() for arm in x.ARMS[p]
                for d in x.plan(p, arm, members)}
        for raw in answers.values():
            self.assertEqual(set(raw), jobs)

    def test_stub_rows_and_forecasts_are_marked(self):
        rng = random.Random(3)
        cei, pairs = x.stub_rows(rng)
        self.assertEqual((len(cei), len(pairs)), (60, 40))
        self.assertTrue(all(r.key.startswith("STUB") for r in cei + pairs))
        models = x.stub_forecasts(cei, pairs, rng)
        self.assertTrue(all(m.stub and m.name.startswith("STUB") for m in models))
        for m in models:
            for p in (v for v in m.cei.values() if v is not None):
                self.assertAlmostEqual(sum(p), 1)

    def test_run_stub_marks_every_part(self):
        result = x.run_stub(draws=200)
        self.assertTrue(result["stub"] and result["contrast"]["stub"])
        self.assertTrue(all(row["stub"] for row in result["table"]))
        self.assertEqual({row["status"] for row in result["table"]},
                         {"kept", "dropped", "unvalidated"})
        self.assertGreater(result["contrast"]["contrast"]["value"], 0)

    def test_render_prefixes_every_stub_line(self):
        lines = x.render(**x.run_stub(draws=200))
        self.assertTrue(lines and all(line.startswith("STUB | ") for line in lines))
        result = x.run_stub(draws=200)
        real_table = [dict(row, stub=False) for row in result["table"]]
        real_contrast = dict(result["contrast"], stub=False)
        self.assertFalse(any(line.startswith("STUB") for line in x.render(real_table,
                                                                         real_contrast)))

    def test_command_line_stub_prints_only_stub_lines_and_writes_nothing(self):
        before = {p.name for p in (ROOT / "results" / "runs").iterdir()}
        done = subprocess.run([sys.executable, "-B", "exposure.py", "--stub"], cwd=ROOT,
                              capture_output=True, text=True, timeout=120)
        self.assertEqual(done.returncode, 0, done.stderr)
        lines = done.stdout.splitlines()
        self.assertTrue(lines and all(line.startswith("STUB | ") for line in lines))
        # Paid runs elsewhere can add files meanwhile, so only a stub or exposure file counts.
        added = {p.name.casefold() for p in (ROOT / "results" / "runs").iterdir()} - before
        self.assertFalse([n for n in added if "stub" in n or "exposure" in n])
        refused = subprocess.run([sys.executable, "-B", "exposure.py"], cwd=ROOT,
                                 capture_output=True, text=True, timeout=60)
        self.assertEqual(refused.returncode, 2)


if __name__ == "__main__":
    unittest.main()
