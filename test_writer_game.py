"""Checks for the writer game. They use an invented situation bank and temporary folders, never the real replies."""
import http.client
import json
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from collections import Counter
from datetime import datetime
from pathlib import Path

import writer_game as wg

PROVENANCE = {"written_by": "Claude Opus 5.5 (claude-opus-5-5), an AI assistant, for these tests", "written_on": "2026-12-18"}
# Invented situations written for these tests. None of the wording comes from Circa, CEI or CSC.
REQUESTS = [
    ("Jo", "Housemate", "could you take the green bin out tonight, my train is late"),
    ("Priya", "Coworker", "any chance you can cover my thursday standup notes"),
    ("Dad", "Parent", "can you call your gran this weekend she keeps asking"),
    ("Sam", "Close friend", "would you be up for helping me shift a sofa saturday morning"),
    ("Alex", "Partner", "can you book the vet for the cat, i keep forgetting"),
    ("Morgan", "Manager", "could you stay an extra hour friday to finish the slides"),
    ("Lee", "Neighbour", "would you mind feeding the fish while we're away for four days"),
    ("Ana", "Sibling", "can i borrow your car on sunday for the airport run"),
    ("Chris", "Club captain", "can you bring the cones and bibs to practice tomorrow"),
    ("Robin", "Old school friend", "fancy proofreading my cover letter tonight"),
]
FIXTURE = [{"id": f"test-{n}", "relationship": rel, "asker": asker, "setting": f"{asker} texts you on a weekday evening.",
            "history": [{"from": "asker", "text": "hey you around?"}, {"from": "writer", "text": "yeah whats up"}],
            "request": request, "context": "neutral", "provenance": PROVENANCE}
           for n, (asker, rel, request) in enumerate(REQUESTS)]
# 24 situations, 8 in each context, for the checks on how stances spread over contexts and pair up.
CONTEXTS = ["welcome", "burden", "neutral"]
MIXED = [dict(FIXTURE[n % len(FIXTURE)], id=f"mixed-{n}", context=CONTEXTS[n % 3]) for n in range(24)]
QUESTION_KEYS = [q["key"] for q in wg.QUESTIONS]


def answer(records, scenarios, kind="reply", reason="implausible"):
    """Saves the game's next item as a reply or skip and returns it, as the server would."""
    item = wg.next_item(scenarios, records)
    if item:
        records.append({"kind": kind, "id": str(len(records)), "scenario_id": item["scenario"]["id"], "stance": item["stance"],
                        **({"reason": reason} if kind == "skip" else {})})
    return item


def one_label_pair(stance, earlier_stances):
    return any(frozenset((stance, earlier)) in wg.ONE_LABEL_APART for earlier in earlier_stances)


def reply_body(item, **changes):
    body = {"scenario_id": item["scenario"]["id"], "scenario_sha256": item["scenario_sha256"], "stance": item["stance"],
            "reply": "ok i can do it i suppose", "agreement": "yes", "willingness": "reluctant", "annoyance": "none",
            "would_send": "close", "realistic": 4, "shown_at": "2026-12-18T10:00:00.000Z",
            "first_key_at": "2026-12-18T10:00:05.000Z", "sent_at": "2026-12-18T10:00:12.000Z", "typing_seconds": 7.04}
    body.update(changes)
    return body


class Game:
    """A real game server on a free port, over a fixture bank and a private file in a temporary folder."""

    def __init__(self, folder, bank=FIXTURE):
        self.bank = folder / "bank.json"
        if not self.bank.exists():
            self.bank.write_text(json.dumps({"scenarios": bank}), "utf-8")
        self.data = folder / "human" / "writer.jsonl"
        self.server = wg.Server(0, self.bank, self.data)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()

    def call(self, method, path, body=None, headers=None, key=True):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        sent = {"Content-Type": "application/json", **({wg.KEY_HEADER: self.server.key} if key else {}), **(headers or {})}
        connection.request(method, path, None if body is None else json.dumps(body), sent)
        response = connection.getresponse()
        raw = response.read()
        connection.close()
        try:
            return response.status, json.loads(raw)
        except ValueError:
            return response.status, raw

    def state(self):
        status, state = self.call("GET", "/api/state")
        assert status == 200, state
        return state

    def lines(self):
        return self.data.read_text("utf-8").splitlines() if self.data.exists() else []


class Assignment(unittest.TestCase):
    def test_every_block_uses_each_stance_once(self):
        records = []
        while answer(records, FIXTURE):
            pass
        stances = [r["stance"] for r in records]
        full_blocks = len(stances) // len(wg.STANCES)
        self.assertGreaterEqual(full_blocks, 8)
        for b in range(full_blocks):
            self.assertEqual(sorted(stances[8 * b:8 * b + 8]), sorted(wg.STANCE_KEYS), b)
        self.assertEqual(len(set(stances[8 * full_blocks:])), len(stances[8 * full_blocks:]))

    def test_situations_repeat_only_once_the_bank_is_used(self):
        records = []
        for _ in range(len(FIXTURE)):
            answer(records, FIXTURE)
        self.assertEqual({r["scenario_id"] for r in records}, {s["id"] for s in FIXTURE})
        while answer(records, FIXTURE):
            pass
        pairs = [(r["scenario_id"], r["stance"]) for r in records]
        self.assertEqual(len(pairs), len(set(pairs)))
        per_request = Counter(r["scenario_id"] for r in records)
        self.assertGreaterEqual(min(per_request.values()), 6)

    def test_returning_situations_go_fewest_replies_first(self):
        records = []
        for _ in range(len(FIXTURE)):
            answer(records, FIXTURE)
        while True:
            counts = Counter(r["scenario_id"] for r in records)
            done = {(r["scenario_id"], r["stance"]) for r in records}
            item = answer(records, FIXTURE)
            if not item:
                break
            open_counts = [counts[s["id"]] for s in FIXTURE if (s["id"], item["stance"]) not in done]
            self.assertEqual(counts[item["scenario"]["id"]], min(open_counts), len(records))

    def test_skip_keeps_the_stance_and_drops_the_situation(self):
        records = []
        for _ in range(3):
            answer(records, FIXTURE)
        skipped = answer(records, FIXTURE, kind="skip")
        after = wg.next_item(FIXTURE, records)
        self.assertEqual(after["stance"], skipped["stance"])
        self.assertNotEqual(after["scenario"]["id"], skipped["scenario"]["id"])
        self.assertEqual(after["position"], skipped["position"])
        while answer(records, FIXTURE):
            pass
        later = [r for r in records[4:] if r["scenario_id"] == skipped["scenario"]["id"]]
        self.assertEqual(later, [])

    def test_a_stance_misfit_skip_keeps_the_situation_for_other_stances(self):
        records = []
        for _ in range(3):
            answer(records, FIXTURE)
        skipped = answer(records, FIXTURE, kind="skip", reason="stance_misfit")
        after = wg.next_item(FIXTURE, records)
        self.assertEqual((after["stance"], after["position"]), (skipped["stance"], skipped["position"]))
        self.assertNotEqual(after["scenario"]["id"], skipped["scenario"]["id"])
        while answer(records, FIXTURE):
            pass
        later = {r["stance"] for r in records[4:] if r["scenario_id"] == skipped["scenario"]["id"]}
        self.assertEqual(later, set(wg.STANCE_KEYS) - {skipped["stance"]})

    def test_each_stance_spreads_evenly_over_contexts(self):
        records = []
        for _ in range(2 * len(MIXED)):
            answer(records, MIXED)
        context_of = {s["id"]: s["context"] for s in MIXED}
        for stance in wg.STANCE_KEYS:
            uses = Counter(context_of[r["scenario_id"]] for r in records if r["stance"] == stance)
            self.assertEqual([uses[c] for c in CONTEXTS], [2, 2, 2], stance)

    def test_returning_situations_make_one_label_pairs_where_they_can(self):
        records = []
        for _ in range(len(MIXED)):
            answer(records, MIXED)
        context_of = {s["id"]: s["context"] for s in MIXED}
        made = 0
        for _ in range(len(MIXED)):
            stances_of = {s["id"]: {r["stance"] for r in records if r["scenario_id"] == s["id"]} for s in MIXED}
            context_uses = Counter((context_of[r["scenario_id"]], r["stance"]) for r in records)
            item = answer(records, MIXED)
            stance = item["stance"]
            open_ = [s for s in MIXED if stance not in stances_of[s["id"]]]
            best = min((len(stances_of[s["id"]]), context_uses[(s["context"], stance)]) for s in open_)
            tied = [s for s in open_ if (len(stances_of[s["id"]]), context_uses[(s["context"], stance)]) == best]
            picked = one_label_pair(stance, stances_of[item["scenario"]["id"]])
            self.assertEqual(picked, any(one_label_pair(stance, stances_of[s["id"]]) for s in tied), len(records))
            made += picked
        self.assertGreater(made, len(MIXED) // 2)

    def test_stance_meanings_use_the_answer_keys(self):
        options = {q["key"]: [o[0] for o in q["options"]] for q in wg.QUESTIONS}
        for stance in wg.STANCES:
            self.assertEqual(list(stance["meaning"]), wg.MEANING_KEYS, stance["key"])
            for part, accepted in stance["meaning"].items():
                self.assertTrue(accepted and set(accepted) <= set(options[part]), (stance["key"], part))
        self.assertIn(frozenset(("happy_yes", "reluctant_yes")), wg.ONE_LABEL_APART)
        self.assertNotIn(frozenset(("happy_yes", "irritated_no")), wg.ONE_LABEL_APART)

    def test_same_saved_records_give_the_same_next_item(self):
        records = []
        for _ in range(13):
            answer(records, FIXTURE)
        self.assertEqual(wg.next_item(FIXTURE, records), wg.next_item(list(FIXTURE), [dict(r) for r in records]))

    def test_nothing_left_gives_none(self):
        records = []
        while answer(records, FIXTURE[:1]):
            pass
        self.assertEqual(sorted(r["stance"] for r in records), sorted(wg.STANCE_KEYS))
        self.assertIsNone(wg.next_item(FIXTURE[:1], records))


class Server(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder)
        self.game = Game(self.folder)
        self.addCleanup(self.game.close)

    def test_record_format(self):
        item = self.game.state()["next"]
        status, state = self.game.call("POST", "/api/reply", reply_body(item))
        self.assertEqual(status, 200, state)
        [line] = self.game.lines()
        record = json.loads(line)
        self.assertEqual(list(record), wg.REPLY_FIELDS)
        self.assertEqual((record["kind"], record["scenario_id"], record["stance"]), ("reply", item["scenario"]["id"], item["stance"]))
        self.assertEqual(record["scenario_sha256"], wg.scenario_sha256(item["scenario"]))
        self.assertEqual([record[k] for k in QUESTION_KEYS], ["yes", "reluctant", "none", "close", 4])
        self.assertEqual((record["typing_seconds"], record["app_version"]), (7.0, wg.APP_VERSION))
        for key in ("shown_at", "first_key_at", "sent_at", "saved_at"):
            self.assertTrue(record[key].endswith("Z"), key)
            self.assertEqual(datetime.fromisoformat(record[key]).utcoffset().total_seconds(), 0)
        self.assertEqual(self.game.data.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.game.data.parent.stat().st_mode & 0o777, 0o700)
        self.assertEqual(state["counts"]["replies"], 1)
        self.assertEqual(state["counts"]["per_stance"][item["stance"]], 1)

    def test_skip_record_format(self):
        item = self.game.state()["next"]
        body = {"scenario_id": item["scenario"]["id"], "scenario_sha256": item["scenario_sha256"], "stance": item["stance"],
                "reason": "implausible", "note": "  nobody texts a manager like this ", "shown_at": "2026-12-18T10:00:00.000Z"}
        status, state = self.game.call("POST", "/api/skip", body)
        self.assertEqual(status, 200, state)
        record = json.loads(self.game.lines()[0])
        self.assertEqual(list(record), wg.SKIP_FIELDS)
        self.assertEqual((record["reason"], record["note"]), ("implausible", "nobody texts a manager like this"))
        self.assertEqual((state["counts"]["replies"], state["counts"]["skips"]), (0, 1))
        self.assertEqual(state["next"]["stance"], item["stance"])

    def test_restart_continues_where_it_stopped(self):
        for _ in range(11):
            status, _ = self.game.call("POST", "/api/reply", reply_body(self.game.state()["next"]))
            self.assertEqual(status, 200)
        before = self.game.state()["next"]
        self.game.close()
        again = Game(self.folder)
        self.addCleanup(again.close)
        after = again.state()
        self.assertEqual(after["next"], before)
        self.assertEqual((after["next"]["block"], after["next"]["position"]), (2, 4))
        self.assertEqual(after["counts"]["replies"], 11)

    def test_stale_or_unchecked_saves_are_refused(self):
        item = self.game.state()["next"]
        other = next(k for k in wg.STANCE_KEYS if k != item["stance"])
        cases = [(409, reply_body(item, stance=other)), (409, reply_body(item, scenario_sha256="0" * 64)),
                 (400, reply_body(item, reply="   ")), (400, reply_body(item, realistic=True)),
                 (400, reply_body(item, annoyance="furious")), (400, reply_body(item, sent_at="2026-12-18T10:00:12")),
                 (400, reply_body(item, typing_seconds=-1)), (400, {k: v for k, v in reply_body(item).items() if k != "would_send"})]
        for expected, body in cases:
            status, answer_body = self.game.call("POST", "/api/reply", body)
            self.assertEqual(status, expected, answer_body)
            self.assertIn("error", answer_body)
        self.assertEqual(self.game.lines(), [])

    def test_undo_removes_only_the_named_last_save(self):
        for _ in range(2):
            self.game.call("POST", "/api/reply", reply_body(self.game.state()["next"], reply="first try"))
        first, second = [json.loads(line) for line in self.game.lines()]
        status, _ = self.game.call("POST", "/api/undo", {"last_id": first["id"]})
        self.assertEqual(status, 409)
        self.assertEqual(len(self.game.lines()), 2)
        status, state = self.game.call("POST", "/api/undo", {"last_id": second["id"]})
        self.assertEqual(status, 200, state)
        self.assertEqual(state["undone"], second)
        self.assertEqual([json.loads(line) for line in self.game.lines()], [first])
        self.assertEqual((state["next"]["scenario"]["id"], state["next"]["stance"]), (second["scenario_id"], second["stance"]))
        self.assertEqual(state["last"]["id"], first["id"])
        self.assertEqual(self.game.data.stat().st_mode & 0o777, 0o600)
        undone = wg.undone_path(self.game.data)
        [kept] = [json.loads(line) for line in undone.read_text("utf-8").splitlines()]
        self.assertEqual({k: v for k, v in kept.items() if k != "undone_at"}, second)
        self.assertEqual(undone.stat().st_mode & 0o777, 0o600)

    def test_undo_is_refused_once_the_bank_offers_another_situation(self):
        first = min(FIXTURE, key=lambda s: wg.draw_order(s["id"]))
        folder = self.folder / "growing"
        folder.mkdir()
        game = Game(folder, bank=[s for s in FIXTURE if s is not first])
        self.addCleanup(game.close)
        status, _ = game.call("POST", "/api/reply", reply_body(game.state()["next"]))
        self.assertEqual(status, 200)
        saved = game.lines()
        game.bank.write_text(json.dumps({"scenarios": FIXTURE}), "utf-8")
        status, refusal = game.call("POST", "/api/undo", {"last_id": json.loads(saved[0])["id"]})
        self.assertEqual(status, 409, refusal)
        self.assertIn("Nothing was undone", refusal["error"])
        self.assertEqual(game.lines(), saved)
        self.assertFalse(wg.undone_path(game.data).exists())

    def test_requests_without_the_key_are_refused(self):
        item = self.game.state()["next"]
        status, _ = self.game.call("POST", "/api/reply", reply_body(item))
        self.assertEqual(status, 200)
        saved = self.game.lines()
        item = self.game.state()["next"]
        skip = {"scenario_id": item["scenario"]["id"], "scenario_sha256": item["scenario_sha256"], "stance": item["stance"],
                "reason": "implausible", "note": "", "shown_at": "2026-12-18T10:00:00.000Z"}
        wrong = {wg.KEY_HEADER: "x" * len(self.game.server.key)}
        answers = [self.game.call("GET", "/api/state", key=False), self.game.call("GET", "/api/state", headers=wrong),
                   self.game.call("POST", "/api/reply", reply_body(item), key=False),
                   self.game.call("POST", "/api/skip", skip, key=False),
                   self.game.call("POST", "/api/undo", {"last_id": json.loads(saved[0])["id"]}, key=False)]
        self.assertEqual([status for status, _ in answers], [403] * 5)
        self.assertTrue(all("printed" in body["error"] for _, body in answers))
        self.assertEqual(self.game.lines(), saved)
        self.assertNotIn(self.game.server.key, json.dumps([body for _, body in answers]))

    def test_other_sites_are_refused(self):
        item = self.game.state()["next"]
        rebinding = self.game.call("GET", "/api/state", headers={"Host": f"attacker.example:{self.game.port}"})
        cross_site = self.game.call("POST", "/api/reply", reply_body(item), {"Origin": "http://attacker.example"})
        plain_text = self.game.call("POST", "/api/reply", reply_body(item), {"Content-Type": "text/plain"})
        self.assertEqual([rebinding[0], cross_site[0], plain_text[0]], [403, 403, 415])
        self.assertEqual(self.game.lines(), [])

    def test_page_is_served_without_the_key(self):
        status, page = self.game.call("GET", "/", key=False)
        self.assertEqual(status, 200)
        self.assertEqual(page, wg.PAGE.read_bytes())
        self.assertNotIn(self.game.server.key.encode(), page)


class Privacy(unittest.TestCase):
    def test_refuses_a_data_file_inside_the_repo(self):
        with self.assertRaisesRegex(ValueError, "inside the git checkout"):
            wg.private_data_path(wg.HERE / "private" / "writer.jsonl")
        self.assertFalse((wg.HERE / "private").exists())

    def test_refuses_a_data_file_inside_any_git_checkout(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / ".git").mkdir()
            with self.assertRaisesRegex(ValueError, "inside the git checkout"):
                wg.private_data_path(Path(folder) / "notes" / "writer.jsonl")
            self.assertFalse((Path(folder) / "notes").exists())

    def test_script_refuses_to_start_on_a_repo_path(self):
        target = wg.HERE / "writer-game-refusal-check"
        with tempfile.TemporaryDirectory() as folder:
            bank = Path(folder) / "bank.json"
            bank.write_text(json.dumps({"scenarios": FIXTURE}), "utf-8")
            try:
                done = subprocess.run([sys.executable, "-B", str(wg.HERE / "writer_game.py"), "--data", str(target / "writer.jsonl"),
                                       "--scenarios", str(bank), "--port", "0"], capture_output=True, text=True, timeout=30)
            finally:
                created = target.exists()
                shutil.rmtree(target, ignore_errors=True)
        self.assertEqual(done.returncode, 2, done.stdout)
        self.assertIn("inside the git checkout", done.stderr)
        self.assertFalse(created)

    def test_default_data_file_is_outside_the_repo(self):
        self.assertFalse(wg.DEFAULT_DATA.resolve().is_relative_to(wg.HERE))
        self.assertEqual(wg.DEFAULT_DATA.parent.name, "human")

    def test_a_broken_line_stops_the_game(self):
        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder) / "writer.jsonl"
            data.write_text('{"kind": "reply", "id": "a", "scenario_id": "x", "stance": "dodge"}\n{"kind": "rep', "utf-8")
            with self.assertRaisesRegex(ValueError, "line 2 is not valid JSON"):
                wg.read_records(data)


class Page(unittest.TestCase):
    page = wg.PAGE.read_text("utf-8")

    def test_page_loads_nothing_from_outside(self):
        self.assertIsNone(re.search(r"https?://|<link|@import|<script src|<img|<iframe|url\(", self.page))
        self.assertNotIn("\u2014", self.page)

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_page_script_parses(self):
        script = re.search(r"<script>(.*)</script>", self.page, re.S)[1]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "page.js"
            path.write_text(script, "utf-8")
            checked = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
        self.assertEqual(checked.returncode, 0, checked.stderr)

    def test_stances_and_labels_are_described_in_the_protocol(self):
        doc = (wg.HERE / "docs" / "writer-game.md").read_text("utf-8")
        for stance in wg.STANCES:
            self.assertIn(stance["name"], doc)
            self.assertIn(stance["description"], doc)
        for question in wg.QUESTIONS:
            self.assertIn(question["question"], doc)
        self.assertNotIn("\u2014", doc)


class Bank(unittest.TestCase):
    def test_fixture_loads(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bank.json"
            path.write_text(json.dumps({"about": "fixture", "scenarios": FIXTURE}), "utf-8")
            self.assertEqual(wg.load_scenarios(path), FIXTURE)

    def test_bad_banks_are_refused(self):
        broken = [dict(FIXTURE[0], history=[{"from": "Jo", "text": "a sender the page can't place"}]), dict(FIXTURE[0], request=" "),
                  {k: v for k, v in FIXTURE[0].items() if k != "provenance"}, dict(FIXTURE[0], provenance={"written_on": "2026-12-18"})]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bank.json"
            for bank in [[FIXTURE[0]], {"scenarios": []}] + [{"scenarios": [scenario]} for scenario in broken]:
                path.write_text(json.dumps(bank), "utf-8")
                with self.assertRaises(ValueError, msg=bank):
                    wg.load_scenarios(path)
            path.write_text(json.dumps({"scenarios": [FIXTURE[0], FIXTURE[0]]}), "utf-8")
            with self.assertRaisesRegex(ValueError, "repeated id"):
                wg.load_scenarios(path)

    @unittest.skipUnless(wg.DEFAULT_SCENARIOS.exists(), "the situation bank has not been written yet")
    def test_real_bank_loads_and_records_its_author(self):
        scenarios = wg.load_scenarios(wg.DEFAULT_SCENARIOS)
        self.assertGreaterEqual(len(scenarios), len(wg.STANCES))
        for scenario in scenarios:
            self.assertIn("Claude Opus 5.5", json.dumps(scenario["provenance"]), scenario["id"])

    @unittest.skipUnless(wg.DEFAULT_SCENARIOS.exists(), "the situation bank has not been written yet")
    def test_real_bank_never_has_the_writer_offer_or_wish(self):
        # An earlier message where the writer offers or wishes for the thing asked turns a refusal into a performance.
        offer = re.compile(r"\b(if you need|need anything|want anything|tell me when|let me know|keen|would love|i'd love|"
                           r"dying to|can't wait|cannot wait|so excited|happy to|need hands|i miss)\b", re.I)
        for scenario in wg.load_scenarios(wg.DEFAULT_SCENARIOS):
            for message in scenario["history"]:
                if message["from"] == "writer":
                    self.assertIsNone(offer.search(message["text"]), scenario["id"])

    @unittest.skipUnless(wg.DEFAULT_SCENARIOS.exists(), "the situation bank has not been written yet")
    def test_real_bank_is_set_in_american_life(self):
        british = re.compile(r"\b(flats?|rota|lift|pitch|parcel|laundrette|netball|mum|favour|neighbour\w*|organis\w*|"
                             r"bins|uni|kit|shops|wardrobe|at yours)\b", re.I)
        for scenario in wg.load_scenarios(wg.DEFAULT_SCENARIOS):
            texts = [scenario[k] for k in ("relationship", "request_type", "asker", "setting", "request")]
            for text in texts + [m["text"] for m in scenario["history"]]:
                self.assertIsNone(british.search(text.replace("_", " ")), (scenario["id"], text))


if __name__ == "__main__":
    unittest.main()
