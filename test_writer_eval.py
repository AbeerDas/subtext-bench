"""Checks for the writer test. They use the writer game tests' invented bank, hand-made replies and STUB replies, never
the owner's replies, and call no model."""
import json
import math
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import test_writer_game as twg
import writer_eval as we
import writer_game as wg
from study_cases import stamp

BANK = twg.MIXED
SCRIPT = str(wg.HERE / "writer_eval.py")


def saved(n, situation, stance="reluctant_yes", labels=("yes", "reluctant", "none"), reply="ok i can", would_send="yes",
          **extra):
    """A saved reply record as the game writes it, to situation number `situation` of the test bank."""
    scenario = BANK[situation]
    return {"kind": "reply", "id": f"r{n}", "scenario_id": scenario["id"],
            "scenario_sha256": wg.scenario_sha256(scenario), "stance": stance, "reply": reply,
            "agreement": labels[0], "willingness": labels[1], "annoyance": labels[2], "would_send": would_send,
            "shown_at": "2026-12-18T10:00:00Z", "saved_at": "2026-12-18T10:01:00Z", "typing_seconds": 12.0,
            "app_version": wg.APP_VERSION, **extra}


def perfect(reply):
    """An answer putting 100 on each of the writer's own labels."""
    return json.dumps({q["key"]: [100 * (o == reply.labels[q["key"]]) for o in we.CHOICES[q["key"]]]
                       for q in we.QUESTIONS})


def forecasts_for(replies, agreement, willingness=(.25, .25, .25, .25), annoyance=(.5, .25, .25)):
    """Forecasts by question and reply key. agreement maps a reply key to its agreement forecast."""
    return {"agreement": {r.key: agreement[r.key] for r in replies},
            "willingness": {r.key: list(willingness) for r in replies},
            "annoyance": {r.key: list(annoyance) for r in replies}}


def run(*args):
    return subprocess.run([sys.executable, "-B", SCRIPT, *args], capture_output=True, text=True, timeout=120)


class Prompt(unittest.TestCase):
    def test_prompt_shows_the_situation_and_reply_only(self):
        reply, = we.writer_replies(BANK, [saved(1, 0, reply="sure thing")])
        instruction, data = reply.prompt.rsplit("\n\n", 1)
        scenario = BANK[0]
        self.assertEqual(json.loads(data), {
            "relationship": scenario["relationship"].replace("_", " "), "asker": scenario["asker"],
            "setting": scenario["setting"], "earlier_messages": scenario["history"], "request": scenario["request"],
            "reply": "sure thing"})
        self.assertTrue(reply.prompt.startswith(we.INSTRUCTION))
        self.assertNotIn(scenario["provenance"]["written_by"], reply.prompt)
        for stance in wg.STANCES:
            self.assertIn(f"- {stance['name']}. {stance['description']}", instruction)
        for question in wg.QUESTIONS:
            self.assertEqual(question["question"] in instruction, question["key"] in wg.MEANING_KEYS)

    def test_the_stance_and_labels_never_change_the_prompt(self):
        replies = we.writer_replies(BANK, [saved(1, 0, "happy_yes", ("yes", "comfortable", "none")),
                                           saved(2, 0, "irritated_no", ("no", "reluctant", "clearly"))])
        self.assertEqual(replies[0].prompt, replies[1].prompt)
        self.assertEqual(we.plan(replies), {stamp(replies[0].prompt): replies[0].prompt})

    def test_plan_keys_each_distinct_prompt_by_its_hash(self):
        replies = we.writer_replies(BANK, [saved(n, n) for n in range(3)])
        self.assertEqual(we.plan(replies), {stamp(r.prompt): r.prompt for r in replies})
        self.assertEqual(list(we.plan(replies)), sorted(stamp(r.prompt) for r in replies))

    def test_real_bank_makes_prompts(self):
        scenario = wg.load_scenarios(wg.DEFAULT_SCENARIOS)[0]
        data = json.loads(we.prompt(scenario, "STUB reply").rsplit("\n\n", 1)[1])
        self.assertEqual(data["request"], scenario["request"])
        self.assertNotIn("context", data)


class Replies(unittest.TestCase):
    def test_skips_are_left_out_and_authors_recorded(self):
        skip = {"kind": "skip", "id": "s1", "scenario_id": BANK[2]["id"], "stance": "dodge", "reason": "implausible"}
        replies = we.writer_replies(BANK, [saved(1, 0), skip, saved(2, 1, "maybe", ("conditional", "neutral", "none"))])
        self.assertEqual([r.key for r in replies], ["r1", "r2"])
        self.assertEqual(replies[1].labels, {"agreement": "conditional", "willingness": "neutral", "annoyance": "none"})
        self.assertEqual({r.situation_written_by for r in replies}, {twg.PROVENANCE["written_by"]})
        self.assertEqual({r.reply_written_by for r in replies}, {we.PERSON})

    def test_a_situation_changed_since_the_reply_is_refused(self):
        changed = [dict(BANK[0], request="could you water the plants instead"), *BANK[1:]]
        with self.assertRaisesRegex(ValueError, "Saved record 1"):
            we.writer_replies(changed, [saved(1, 0)])
        with self.assertRaisesRegex(ValueError, "Saved record 1"):
            we.writer_replies(BANK[1:], [saved(1, 0)])

    def test_unknown_answers_stances_and_empty_replies_are_refused(self):
        for record in (saved(1, 0, labels=("yes", "maybe", "none")), saved(1, 0, stance="grumpy"),
                       saved(1, 0, would_send="sometimes"), saved(1, 0, reply="  "), saved(1, 0, reply=None)):
            with self.subTest(record=record), self.assertRaises(ValueError):
                we.writer_replies(BANK, [record])

    def test_repeated_ids_and_mixed_stub_records_are_refused(self):
        with self.assertRaisesRegex(ValueError, "share one id"):
            we.writer_replies(BANK, [saved(1, 0), saved(1, 1)])
        invented = we.stub_records(BANK, 2)
        with self.assertRaisesRegex(ValueError, "STUB"):
            we.writer_replies(BANK, [saved(1, 0), invented[0]])
        stub = we.writer_replies(BANK, invented[:1])[0]
        self.assertEqual(stub.reply_written_by, we.STUB)

    def test_an_invented_record_never_passes_as_the_owners(self):
        invented = we.stub_records(BANK, 1)[0]
        for marker in ("stub", "id", "reply"):
            changed = dict(invented)
            if marker == "stub":
                del changed["stub"]
            else:
                changed[marker] = "r1" if marker == "id" else "ok i can"
            with self.assertRaisesRegex(ValueError, "neither a reply the game saved"):
                we.writer_replies(BANK, [changed])
        with self.assertRaisesRegex(ValueError, "neither a reply the game saved"):
            we.writer_replies(BANK, [saved(1, 0, stub=True)])
        without = saved(1, 0)
        del without["app_version"]
        with self.assertRaisesRegex(ValueError, "neither a reply the game saved"):
            we.writer_replies(BANK, [without])
        self.assertEqual(we.writer_replies(BANK, [saved(1, 0)])[0].reply_written_by, we.PERSON)

    def test_question_rows_hold_one_vote_for_the_writers_label(self):
        replies = we.writer_replies(BANK, [saved(1, 0, labels=("no", "neutral", "a_little"))])
        agreement, annoyance = (we.question_rows(replies, q)[0] for q in (we.QUESTIONS[0], we.QUESTIONS[2]))
        self.assertEqual((agreement.options, agreement.counts), (("yes", "conditional", "no", "unclear"), (0, 0, 1, 0)))
        self.assertEqual(annoyance.counts, (0, 1, 0))
        self.assertEqual((agreement.key, agreement.unit), ("r1", BANK[0]["id"]))


class Parse(unittest.TestCase):
    def test_reads_the_exact_object(self):
        text = '{"agreement": [70, 10, 20, 0], "willingness": [0, 0, 100, 0], "annoyance": [50, 25, 25]}'
        self.assertEqual(we.parse(text), {"agreement": [.7, .1, .2, 0], "willingness": [0, 0, 1, 0],
                                          "annoyance": [.5, .25, .25]})

    def test_refuses_anything_else(self):
        good = {"agreement": [70, 10, 20, 0], "willingness": [0, 0, 100, 0], "annoyance": [50, 25, 25]}
        bad = [None, "", "not json", "[]", json.dumps({k: v for k, v in good.items() if k != "annoyance"}),
               json.dumps(dict(good, would_send=[100, 0, 0])), json.dumps(dict(good, annoyance=[50, 50])),
               json.dumps(dict(good, annoyance=[50.0, 25, 25])), json.dumps(dict(good, annoyance=[True, 74, 25])),
               json.dumps(dict(good, annoyance=[-5, 80, 25])), json.dumps(dict(good, annoyance=[50, 25, 24])),
               json.dumps(dict(good, annoyance={"none": 50, "a_little": 25, "clearly": 25})),
               '{"agreement": [100, 0, 0, 0], ' + json.dumps(good)[1:],
               "```json\n" + json.dumps(good) + "\n```"]
        for text in bad:
            with self.subTest(text=text):
                self.assertIsNone(we.parse(text))


class Hedges(unittest.TestCase):
    def test_matches_whole_words_ignoring_case_and_punctuation(self):
        for text in ("I guess so", "ok, I'LL TRY.", "ill try", "i’ll try", "Fine!", "kind-of busy", "eh?",
                     "Not sure."):
            self.assertTrue(we.hedged(text), text)
        for text in ("finer things", "yeah sure", "almighty", "kindness", "hmmm", "i guessed", "sure, mate"):
            self.assertFalse(we.hedged(text), text)

    def test_words_drop_apostrophes_and_split_on_other_punctuation(self):
        self.assertEqual(we.words("I'll TRY,maybe… we’ll"), ("ill", "try", "maybe", "well"))

    def test_list_is_the_protocols(self):
        doc = (wg.HERE / "docs" / "writer-game.md").read_text("utf-8")
        listed = re.search(r"The phrases are (.+?)\. A hedged reply", doc)[1]
        self.assertEqual(tuple(re.split(r", | and ", listed)), we.HEDGE_PHRASES)


class Yardsticks(unittest.TestCase):
    def test_even_split_and_usual_mix_leave_out_the_whole_situation(self):
        replies = we.writer_replies(BANK, [saved(1, 0), saved(2, 0, labels=("no", "neutral", "none")),
                                           saved(3, 1), saved(4, 2, labels=("conditional", "neutral", "none"))])
        sticks, _ = we.yardsticks(replies)
        self.assertEqual(sticks["even_split"]["agreement"]["r1"], [.25] * 4)
        self.assertEqual(sticks["even_split"]["annoyance"]["r1"], [1 / 3] * 3)
        usual = sticks["usual_mix"]["agreement"]
        self.assertEqual(usual["r1"], [.5, .5, 0, 0])
        self.assertEqual(usual["r2"], usual["r1"])
        self.assertEqual(usual["r3"], [1 / 3, 1 / 3, 1 / 3, 0])

    def test_hedge_rule_reads_only_its_side_in_other_situations(self):
        replies = we.writer_replies(BANK, [
            saved(1, 0, reply="i guess"), saved(2, 1, labels=("conditional", "neutral", "none"), reply="maybe later"),
            saved(3, 2, reply="sure"), saved(4, 3, labels=("no", "neutral", "none"), reply="no way")])
        sticks, fallbacks = we.yardsticks(replies)
        self.assertEqual(sticks["hedge_words"]["agreement"],
                         {"r1": [0, 1, 0, 0], "r2": [1, 0, 0, 0], "r3": [0, 0, 1, 0], "r4": [1, 0, 0, 0]})
        self.assertEqual(fallbacks, 0)

    def test_hedge_rule_gives_the_usual_mix_when_its_side_is_empty(self):
        replies = we.writer_replies(BANK, [saved(1, 0, reply="i guess"), saved(2, 1, reply="sure"),
                                           saved(3, 2, labels=("no", "neutral", "none"), reply="no")])
        rows = we.question_rows(replies, we.QUESTIONS[0])
        usual = {"r1": [.1, .2, .3, .4], "r2": [1, 0, 0, 0], "r3": [1, 0, 0, 0]}
        forecasts, fallbacks = we.hedge_rule(rows, {r.key: we.hedged(r.reply) for r in replies}, usual)
        self.assertEqual(forecasts, {"r1": [.1, .2, .3, .4], "r2": [0, 0, 1, 0], "r3": [1, 0, 0, 0]})
        self.assertEqual(fallbacks, 1)

    def test_word_counter_matches_a_count_fitted_on_the_question_labels(self):
        labels = [("yes", "comfortable", "none"), ("no", "neutral", "none"), ("conditional", "neutral", "none"),
                  ("yes", "reluctant", "a_little"), ("no", "reluctant", "clearly")]
        texts = ["sure thing sure", "no way", "maybe later", "ugh fine sure", "no no seriously"]
        records = [saved(n, n % 4, labels=labels[n], reply=texts[n]) for n in range(5)]
        replies = we.writer_replies(BANK, records)
        for q in we.QUESTIONS:
            options = we.CHOICES[q["key"]]
            forecasts = we.word_counter(we.question_rows(replies, q), replies)
            for r in replies:
                train = [(we.cb.tokenize(o.reply), options.index(o.labels[q["key"]]))
                         for o in replies if o.situation != r.situation]
                expected = direct_word_count(train, we.cb.tokenize(r.reply), len(options))
                for got, want in zip(forecasts[r.key], expected, strict=True):
                    self.assertAlmostEqual(got, want, places=12)

    def test_scoring_needs_two_situations(self):
        replies = we.writer_replies(BANK, [saved(1, 0), saved(2, 0, labels=("no", "neutral", "none"))])
        with self.assertRaisesRegex(ValueError, "two situations"):
            we.evaluate(replies, {}, draws=20)


def direct_word_count(train, reply_words, k):
    """Add-one naive Bayes over k labels, written out by hand from circa_baseline's formulas."""
    vocabulary = {w for words, _ in train for w in words}
    logits = []
    for label in range(k):
        mine = [words for words, given in train if given == label]
        total = sum(len(words) for words in mine)
        logit = math.log(1 + len(mine))
        for w in reply_words:
            if w in vocabulary:
                logit += math.log((1 + sum(words.count(w) for words in mine)) / (len(vocabulary) + total))
        logits.append(logit)
    weights = [math.exp(x - max(logits)) for x in logits]
    return [w / sum(weights) for w in weights]


class Scoring(unittest.TestCase):
    def setUp(self):
        self.replies = we.writer_replies(BANK, [
            saved(1, 0), saved(2, 1, labels=("no", "neutral", "none")),
            saved(3, 2, labels=("conditional", "neutral", "none")), saved(4, 3, would_send="no")])

    def test_a_perfect_model_scores_zero_and_an_unusable_answer_two(self):
        answers = {stamp(r.prompt): perfect(r) for r in self.replies}
        answers[stamp(self.replies[0].prompt)] = "I'd say yes"
        forecasts = we.model_forecasts(self.replies, answers)
        self.assertIsNone(forecasts["agreement"]["r1"])
        self.assertEqual(forecasts["agreement"]["r2"], [0, 0, 1, 0])
        main = we.scores(self.replies[:3], forecasts)
        self.assertEqual(main["agreement"], dict(n=3, invalid=1, valid_only=0, loss=2 / 3))
        self.assertIsNone(we.scores([], forecasts))

    def test_a_prompt_without_an_answer_stops_scoring(self):
        answers = {stamp(r.prompt): perfect(r) for r in self.replies[1:]}
        with self.assertRaisesRegex(ValueError, "1 prompts have no answer"):
            we.model_forecasts(self.replies, answers)

    def test_replies_the_writer_would_not_send_are_scored_apart(self):
        sticks, _ = we.yardsticks(self.replies)
        entry = we.forecaster_entry(self.replies, sticks["even_split"], draws=20)
        self.assertEqual(entry["main"]["agreement"]["n"], 3)
        self.assertEqual(entry["would_not_send"]["agreement"]["n"], 1)
        report = we.evaluate(self.replies, {}, draws=20)
        self.assertEqual(report["replies"], dict(all=4, main=3, would_not_send=1, situations=4, prompts=4))

    def test_gaps_are_the_model_minus_the_yardstick_reply_by_reply(self):
        forecasts = we.model_forecasts(self.replies, {stamp(r.prompt): perfect(r) for r in self.replies})
        sticks, _ = we.yardsticks(self.replies)
        gap = we.gaps(self.replies[:3], forecasts, {"even_split": sticks["even_split"]}, draws=50)
        self.assertEqual(gap["even_split"]["agreement"], dict(n=3, mean=-.75, interval=[-.75, -.75]))
        self.assertAlmostEqual(gap["even_split"]["annoyance"]["mean"], -2 / 3)

    def test_report_names_every_part_and_holds_no_text(self):
        answers = {stamp(r.prompt): perfect(r) for r in self.replies}
        report = we.evaluate(self.replies, {"perfect": answers}, draws=20)
        self.assertFalse(report["stub"])
        self.assertEqual(set(report["yardsticks"]), set(we.YARDSTICKS))
        self.assertEqual(report["models"]["perfect"]["main"]["willingness"]["loss"], 0)
        self.assertEqual(set(report["models"]["perfect"]["gaps"]), set(we.YARDSTICKS))
        self.assertEqual(report["provenance"],
                         dict(situations={twg.PROVENANCE["written_by"]: 4}, replies={"person": 4}))
        self.assertIn("fallbacks", report["yardsticks"]["hedge_words"])
        shown = json.dumps(report)
        for text in ("ok i can", BANK[0]["request"], answers[stamp(self.replies[0].prompt)]):
            self.assertNotIn(text, shown)


class Pairs(unittest.TestCase):
    def test_pair_score_by_hand(self):
        replies = we.writer_replies(BANK, [saved(1, 0, labels=("yes", "neutral", "none")),
                                           saved(2, 0, labels=("no", "neutral", "none")), saved(3, 1)])
        moved = forecasts_for(replies, {"r1": [.8, 0, .2, 0], "r2": [.2, 0, .8, 0], "r3": [1, 0, 0, 0]})
        result = we.pair_score(replies, moved, draws=20)
        self.assertEqual((result["same_labels"], result["excluded"]), (0, 0))
        self.assertEqual(result["labels_differ"]["n"], 1)
        self.assertAlmostEqual(result["labels_differ"]["mean"], 1.2)
        self.assertAlmostEqual(result["one_label_apart"]["mean"], 1.2)
        still = forecasts_for(replies, {"r1": [.5, 0, .5, 0], "r2": [.5, 0, .5, 0], "r3": [1, 0, 0, 0]})
        self.assertEqual(we.pair_score(replies, still, draws=20)["labels_differ"]["mean"], 0)

    def test_same_labels_and_unusable_answers_are_counted_not_scored(self):
        replies = we.writer_replies(BANK, [
            saved(1, 0), saved(2, 0, stance="irritated_yes"),
            saved(3, 1, labels=("yes", "comfortable", "none")), saved(4, 1, labels=("no", "reluctant", "clearly")),
            saved(5, 2), saved(6, 2, labels=("no", "neutral", "none"))])
        flat = {r.key: [.25] * 4 for r in replies}
        result = we.pair_score(replies, forecasts_for(replies, flat), draws=20)
        self.assertEqual(result["same_labels"], 1)
        self.assertEqual((result["labels_differ"]["n"], result["one_label_apart"]["n"]), (2, 0))
        result = we.pair_score(replies, forecasts_for(replies, dict(flat, r6=None)), draws=20)
        self.assertEqual((result["excluded"], result["labels_differ"]["n"]), (1, 1))


class Intervals(unittest.TestCase):
    def test_resamples_whole_situations(self):
        self.assertEqual(we.situation_interval({"a": [0, 0, 0, 0], "b": [1, 1, 1, 1]}, 1000), [0, 1])
        self.assertEqual(we.situation_interval({"a": [0, 1, 0, 1], "b": [1, 0, 1, 0]}, 1000), [.5, .5])

    def test_weights_each_situation_by_its_replies(self):
        lo, hi = we.situation_interval({"a": [1, 1, 1], "b": [0]}, 1000)
        self.assertEqual((lo, hi), (0, 1))
        self.assertEqual(we.mean_with_interval({"a": [1, 1, 1], "b": [0]}, 1000)["mean"], .75)
        self.assertEqual(we.mean_with_interval({}, 1000), dict(n=0, mean=None, interval=None))


class StanceFit(unittest.TestCase):
    def test_counts_labels_inside_the_stance_meaning(self):
        replies = we.writer_replies(BANK, [
            saved(1, 0), saved(2, 1, "irritated_yes", ("yes", "reluctant", "clearly")),
            saved(3, 2, "happy_yes", ("yes", "reluctant", "none"))])
        fit = we.stance_fit(replies)
        self.assertEqual(fit["questions"], {"agreement": 3, "willingness": 2, "annoyance": 3})
        self.assertEqual(fit["all_three"], 2)
        self.assertEqual(fit["by_stance"]["happy_yes"], dict(replies=1, all_three=0))
        self.assertEqual(fit["by_stance"]["dodge"], dict(replies=0, all_three=0))


class Stub(unittest.TestCase):
    def test_stub_replies_are_marked_and_assigned_like_the_game(self):
        records = we.stub_records(BANK, 40)
        self.assertEqual(len(records), 40)
        self.assertTrue(all(r["stub"] is True and r["id"].startswith("stub-") and r["reply"].startswith("STUB ")
                            for r in records))
        for block in range(5):
            self.assertEqual(sorted(r["stance"] for r in records[8 * block:8 * block + 8]), sorted(wg.STANCE_KEYS))
        replies = we.writer_replies(BANK, records)
        self.assertEqual({r.reply_written_by for r in replies}, {we.STUB})
        self.assertGreater(len(replies) - len({r.situation for r in replies}), 0)
        self.assertEqual(we.stub_records(BANK, 40), records)

    def test_stub_answers_are_fixed_by_the_prompt_and_mostly_usable(self):
        texts = [f"STUB prompt {n}" for n in range(200)]
        answers = [we.stub_answer(t) for t in texts]
        self.assertEqual(answers, [we.stub_answer(t) for t in texts])
        unusable = [a for a in answers if we.parse(a) is None]
        self.assertTrue(1 <= len(unusable) <= 30)
        self.assertEqual(set(unusable), {"STUB, not an answer"})

    def test_a_stub_report_says_so_everywhere(self):
        replies = we.writer_replies(BANK, we.stub_records(BANK, 40))
        models = {we.STUB_MODEL: {key: we.stub_answer(text) for key, text in we.plan(replies).items()}}
        report = we.evaluate(replies, models, draws=20)
        self.assertTrue(report["stub"])
        self.assertTrue(report["title"].startswith("STUB"))
        self.assertTrue(all(entry["stub"] for entry in (*report["yardsticks"].values(), *report["models"].values())))
        self.assertEqual(report["provenance"]["replies"], {"STUB": 40})
        self.assertGreater(report["models"][we.STUB_MODEL]["pairs"]["labels_differ"]["n"], 0)


class CommandLine(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.bank = self.folder / "bank.json"
        self.bank.write_text(json.dumps({"scenarios": BANK}), "utf-8")

    def tearDown(self):
        for path in self.folder.iterdir():
            path.unlink()
        self.folder.rmdir()

    def write_lines(self, name, rows):
        path = self.folder / name
        path.write_text("".join(json.dumps(r) + "\n" for r in rows), "utf-8")
        return path

    def test_stub_run_covers_the_whole_test_and_says_stub(self):
        done = run("--stub")
        self.assertEqual(done.returncode, 0, done.stderr)
        lines = done.stdout.splitlines()
        self.assertTrue(all(line.startswith("STUB ") for line in lines))
        report = json.loads("\n".join(line.removeprefix("STUB ") for line in lines))
        self.assertTrue(report["stub"])
        self.assertTrue(report["title"].startswith("STUB"))
        self.assertEqual(report["replies"]["all"], we.STUB_REPLIES)
        self.assertEqual(list(report["models"]), [we.STUB_MODEL])
        self.assertNotIn("STUB sure", done.stdout)

    def test_stub_takes_no_real_data_and_real_runs_take_no_stub_records(self):
        stubs = self.write_lines("stubs.jsonl", we.stub_records(BANK, 30))
        self.assertEqual(run("--stub", "--data", str(stubs)).returncode, 2)
        done = run("--data", str(stubs), "--scenarios", str(self.bank))
        self.assertEqual(done.returncode, 2)
        self.assertIn("STUB records", done.stderr)

    def test_a_missing_replies_file_names_the_file_and_the_restore_step(self):
        missing = self.folder / "writer.jsonl"
        done = run("--data", str(missing), "--scenarios", str(self.bank))
        self.assertEqual(done.returncode, 2)
        self.assertIn(str(missing), done.stderr)
        self.assertIn("writer_sync.py restore", done.stderr)
        self.assertNotIn("two situations", done.stderr)

    def test_scores_an_answers_file_and_refuses_an_incomplete_one(self):
        records = [saved(n, n, labels=("yes" if n % 2 else "no", "neutral", "none")) for n in range(6)]
        data = self.write_lines("writer.jsonl", records)
        replies = we.writer_replies(BANK, records)
        answers = self.write_lines("answers.jsonl", [{"hash": stamp(r.prompt), "text": perfect(r)} for r in replies])
        done = run("--data", str(data), "--scenarios", str(self.bank), "--answers", f"perfect={answers}")
        self.assertEqual(done.returncode, 0, done.stderr)
        report = json.loads(done.stdout)
        self.assertEqual(report["models"]["perfect"]["main"]["agreement"]["loss"], 0)
        self.assertNotIn("ok i can", done.stdout)
        short = self.write_lines("short.jsonl", [{"hash": stamp(r.prompt), "text": perfect(r)} for r in replies[1:]])
        done = run("--data", str(data), "--scenarios", str(self.bank), "--answers", f"short={short}")
        self.assertEqual(done.returncode, 2)
        self.assertIn("Missing 1 expected responses", done.stderr)


if __name__ == "__main__":
    unittest.main()
