"""Aggregate-only checks for the local dashboard and the results history. No private data or provider needed."""
import contextlib
import copy
import html
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import dashboard

STEP_STATUSES = {"done", "now", "next", "later", "on-hold"}
CHECK_STATUSES = {"open", "planned", "running", "fixed"}
SEVERITIES = {"critical", "major", "minor"}
SCORED_TESTS = {"pairs", "contrast", "cei", "csc"}
# The narrowest drawing area a 375-pixel phone gives a chart once the page gutters and card padding are taken off.
PHONE_CHART_WIDTH = 301
# Stands in for the browser so the page script can draw chapters in node. WIDTH is the width of the chapter area.
PAGE_STUB = """
const WIDTH = %d;
const stubs = {};
const stub = id => stubs[id] ||= {id, innerHTML: '', textContent: '', hidden: false, clientWidth: WIDTH, style: {}, dataset: {}, querySelector: () => null, firstChild: {innerHTML: ''}, setAttribute() {}, focus() {}, scrollIntoView() {}};
globalThis.document = {getElementById: stub, addEventListener() {}, querySelector: () => null, querySelectorAll: () => [], activeElement: null, body: {}, documentElement: {dataset: {}}};
globalThis.window = {addEventListener() {}, scrollTo() {}};
globalThis.location = {hash: ''};
globalThis.history = {pushState() {}};
globalThis.localStorage = {getItem: () => null, setItem() {}};
globalThis.CSS = {escape: s => s};
globalThis.innerWidth = WIDTH + 32;
globalThis.innerHeight = 800;
globalThis.setInterval = () => 0;
"""
# Rough glyph widths in ems for the page's system font, regular and bold, used to estimate how far a line of SVG text runs.
GLYPH_EM = {False: 0.53, True: 0.58}
SVG_TEXT_SIZES = {"tick": (12, False), "rowlabel": (13, False), "rowsub": (11, False), "reflabel": (12, False), "grouphead": (12, True), "st": (13, False),
                  "sm": (12, False), "sb": (13, True), "big-num": (30, True), "colhead": (12, True), "on-ink": (12, True)}


def run_page(data, script, width=720):
    """Draws the built page in node with a stand-in browser, runs the script and returns what its last line prints as JSON."""
    page = re.search(r"<script>(.*)</script>", dashboard.build(data), re.S)[1]
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "page.js"
        path.write_text(PAGE_STUB % width + page + "\n" + script, "utf-8")
        done = subprocess.run(["node", str(path)], capture_output=True, text=True)
    if done.returncode:
        raise AssertionError(done.stderr)
    return json.loads(done.stdout.strip().splitlines()[-1])


def svg_text_problems(svg):
    """Lines of SVG text that run outside the drawing or onto each other, judged by estimated width."""
    width = float(re.search(r'viewBox="0 0 ([\d.]+) ', svg)[1])
    boxes = []
    for cls, attrs, text in re.findall(r'<text class="([^"]+)"([^>]*)>([^<]*)</text>', svg):
        size, bold = SVG_TEXT_SIZES[cls]
        x, y = float(re.search(r' x="([-\d.]+)"', attrs)[1]), float(re.search(r' y="([-\d.]+)"', attrs)[1])
        anchor = (re.search(r'text-anchor="(\w+)"', attrs) or [None, "start"])[1]
        run = len(html.unescape(text)) * size * GLYPH_EM[bold]
        start = x - run if anchor == "end" else x - run / 2 if anchor == "middle" else x
        boxes.append((html.unescape(text), start, start + run, y, size))
    problems = [f"{t!r} runs from {a:.0f} to {b:.0f} of {width:.0f}" for t, a, b, _, _ in boxes if a < -1 or b > width + 1]
    for i, (t1, a1, b1, y1, s1) in enumerate(boxes):
        for t2, a2, b2, y2, s2 in boxes[i + 1:]:
            if abs(y1 - y2) < 0.7 * min(s1, s2) and min(b1, b2) - max(a1, a2) > 1:
                problems.append(f"{t1!r} overlaps {t2!r}")
    return problems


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

    def test_frontier_gaps_match_the_scores_drawn_beside_them(self):
        frontier = [r for r in self.data["runs"] if "yardsticks" in r]
        self.assertTrue(frontier)
        for run in frontier:
            refs = {r["key"]: r for r in self.data["references"]["tests"][run["task"]]["references"]}
            self.assertLessEqual(set(run["yardsticks"]), set(refs), run["id"])
            self.assertEqual(set(run["comparison"]), set(run["models"]), run["id"])
            for key, model in run["models"].items():
                for yardstick in run["yardsticks"]:
                    gap = run["comparison"][key][yardstick]
                    low, high = gap["interval"]
                    self.assertLessEqual(low, gap["delta"])
                    self.assertLessEqual(gap["delta"], high)
                    self.assertAlmostEqual(gap["delta"], model["views"]["full"]["loss"] - refs[yardstick]["loss"], 6)

    def test_page_loads_nothing_from_outside(self):
        page = dashboard.TEMPLATE.read_text("utf-8")
        self.assertIsNone(re.search(r"https?://|<link|@import|<script src", page))
        self.assertNotIn("\u2014", page)

    def test_every_example_box_is_labelled_invented(self):
        page = dashboard.TEMPLATE.read_text("utf-8")
        boxes = re.findall(r'class="example"[^>]*>(.{0,20})', page)
        self.assertTrue(boxes)
        for start in boxes:
            self.assertTrue(start.startswith("' + exampleTag"), start)
        self.assertIn("const exampleTag = '<div class=\"tag\">Invented example, not from the data</div>';", page)

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_page_script_parses(self):
        script = re.search(r"<script>(.*)</script>", dashboard.build(self.data), re.S)[1]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "page.js"
            path.write_text(script, "utf-8")
            checked = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
        self.assertEqual(checked.returncode, 0, checked.stderr)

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

    def test_load_names_a_broken_diagnostic(self):
        with tempfile.TemporaryDirectory() as folder:
            copy_of = Path(folder) / "results"
            shutil.copytree(dashboard.RESULTS, copy_of)
            (copy_of / "diagnostics").mkdir(exist_ok=True)
            (copy_of / "diagnostics/2026-12-18-broken.json").write_text(json.dumps({"schema": 1, "id": "2026-12-18-broken"}))
            original, dashboard.RESULTS = dashboard.RESULTS, copy_of
            try:
                with self.assertRaisesRegex(ValueError, "2026-12-18-broken.json is missing"):
                    dashboard.load()
            finally:
                dashboard.RESULTS = original

    def test_rescored_answers_add_no_cost(self):
        for run in self.data["runs"]:
            for model in run["models"].values():
                if model.get("source"):
                    self.assertEqual((model["run"]["returned"], model["run"]["usd"]), (0, 0), run["id"])


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class PageDrawing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = dashboard.load()
        cls.bare = copy.deepcopy(cls.data)
        cls.bare["references"] = None

    def chapters(self, data):
        pages = run_page(data, """
const out = {};
for (const [k] of CHAPTERS) { chapter = k; render(); out[k] = document.getElementById('view').innerHTML; }
for (const [t] of TESTS) { test = t; out['scores-' + t] = scoresByTest(); }
console.log(JSON.stringify(out));""")
        return {name: html.unescape(page) for name, page in pages.items()}

    def test_every_chapter_draws_with_and_without_the_yardstick_file(self):
        for data in (self.data, self.bare):
            for name, page in self.chapters(data).items():
                self.assertNotIn("could not be drawn", page, name)

    def test_without_the_yardstick_file_no_sentence_claims_the_best_yardstick(self):
        full, bare = " ".join(self.chapters(self.data).values()), " ".join(self.chapters(self.bare).values())
        self.assertIn("the best yardstick", full)
        for claim in ("the best yardstick", "Strongest", "The dashed line is the rule"):
            self.assertNotIn(claim, bare)
        self.assertIn("weren't loaded, so this is a low bar", bare)

    def test_game_calls_the_even_split_a_tie_with_itself(self):
        even, match = run_page(self.data, "gameShown = true; game = [20, 20, 20, 20, 20]; const even = gameSentence(); preset('match'); console.log(JSON.stringify([even, gameSentence()]));")
        self.assertTrue(even.startswith("That is the even split itself"), even)
        self.assertTrue(match.startswith("That matches the readers"), match)

    def test_reply_count_leaves_out_letter_scores(self):
        hosted = sum(t["returned"] for t in self.data["pilot"]["totals"].values())
        hosted += sum(m["run"]["returned"] for run in self.data["runs"] if run.get("method") != "letters" for m in run["models"].values())
        hosted += sum(d["returned"] for d in self.data["diagnostics"])
        self.assertEqual(run_page(self.data, "console.log(JSON.stringify(replies()));"), hosted)

    def test_reply_only_failures_count_answers_not_scored_rows(self):
        pairs, page = self.data["pilot"]["tasks"]["pairs"], self.chapters(self.data)["scores-pairs"]
        for model in pairs["direct"].values():
            rows = model["views"]["answer"]["invalid"]
            if rows:
                self.assertIn(f"gave {rows * pairs['units'] // pairs['rows']} unusable reply-only answers", page)
                self.assertIn(f"{rows} scores in all", page)

    def test_fixed_order_and_call_settings_are_named_beside_the_frontier_results(self):
        pages = self.chapters(self.data)
        self.assertIn("with a fixed answer order and thinking off", pages["overview"])
        self.assertIn("The first pilot and the older models saw one fixed order", pages["how"])
        self.assertIn("the model, the answer order and the call settings", pages["results"])
        self.assertIn("Emotions and sarcasm were not part of", pages["results"])

    def test_shuffled_reruns_come_before_the_fixed_order_history(self):
        if not any(r.get("method") == "shuffled" for r in self.data["runs"]):
            self.skipTest("no shuffled reruns saved")
        page = self.chapters(self.data)["results"]
        self.assertIn("read these as history", page)
        self.assertLess(page.index("Every model with shuffled answer orders"), page.index("Scores by test, fixed order"))

    def test_walkthrough_text_stays_inside_its_charts_on_a_phone(self):
        drawn = run_page(self.data, """
const out = [pipelineSVG(), ...STEPS.map(s => s.draw()), emoDemoHTML()];
for (let i = 0; i < orders(CIRCA_SHORT.length).length; i++) { orderAt = i; out.push(shuffleHTML()); }
gameShown = true; out.push(gameOut());
console.log(JSON.stringify(out));""", PHONE_CHART_WIDTH + 42)
        svgs = [svg for part in drawn for svg in re.findall(r'<svg class="chart".*?</svg>', part, re.S)]
        self.assertGreater(len(svgs), 20)
        for svg in svgs:
            self.assertEqual(svg_text_problems(svg), [], re.search(r"<title>(.*?)</title>", svg)[1])


if __name__ == "__main__":
    unittest.main()
