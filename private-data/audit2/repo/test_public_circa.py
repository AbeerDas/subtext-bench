"""Synthetic fixtures only. No Circa download required."""
import io
import unittest
from contextlib import redirect_stdout

from public_circa import analyze, iter_circa, peer_loss, report


HEADER = "id\tcontext\tquestion-X\tcanquestion-X\tanswer-Y\tjudgements\tgoldstandard1\tgoldstandard2\n"


def pair(key, answer, votes="Yes#Yes#Yes#Yes#Yes"):
    # Deliberately leave aggregate fields uninformative. Counts must come from votes.
    return f"{key}\tmovie\tMaybe later?\t\t{answer}\t{votes}\tNA\tNA\n"


class CircaTest(unittest.TestCase):
    def test_strict_and_relaxed(self):
        cases = (pair(1, "I GUESS, maybe.", "Yes#Yes#Probably yes / sometimes yes#No#No")
                 + pair(2, "whatever!", "Other#Other#Other#Probably no#No")
                 + pair(3, "maybeish"))
        groups = analyze(io.StringIO(HEADER + cases))
        all_pairs = groups["All pairs"]
        self.assertEqual(all_pairs.rows, 3)
        self.assertEqual(all_pairs.unanimous, 1)
        self.assertEqual(sum(all_pairs.votes.values()), 15)
        self.assertEqual(all_pairs.majority, {"Yes": 1, "No majority": 1, "Other": 1})
        self.assertEqual(all_pairs.relaxed_split, 0)
        for cue in ("i guess", "maybe", "whatever", "None of these"):
            self.assertEqual(groups[cue].rows, 1)

    def test_middle_and_uncertainty(self):
        answer = "I am not sure how X will interpret Y’s answer"
        votes = [answer, answer.replace("’", "'"), "In the middle, neither yes nor no",
                 "Yes, subject to some conditions", "No"]
        group = analyze(io.StringIO(HEADER + pair(1, "hmm", "#".join(votes))))["All pairs"]
        self.assertEqual(group.votes["Unsure"], 2)
        self.assertEqual(group.majority["No majority"], 1)
        self.assertEqual(group.relaxed_split, 0)

    def test_held_out_reader(self):
        self.assertEqual(peer_loss(["Yes"] * 5), 0.0)
        # With 4 yes, 1 no, each held-out yes loses 0.125, the no loses 2.
        self.assertEqual(peer_loss(["Yes"] * 4 + ["No"]), 0.5)
        self.assertEqual(peer_loss(list("abcde")), 1.25)
        self.assertAlmostEqual(peer_loss(["Yes", "Yes", "Yes", "No"]), 2 / 3)

    def test_four_votes_and_gold_checks(self):
        four = pair(1, "Oh, whatever... yeah!", "Yes#Yes#Probably yes / sometimes yes#No")
        four = four.replace("movie", "music").replace("NA\tNA", "NA\tYes")
        five = pair(2, "Whatever.").replace("movie", "food")
        raw, votes = next(iter_circa(io.StringIO(HEADER + four)))
        self.assertEqual(raw["id"], "1")
        self.assertEqual(len(votes), 4)
        groups = analyze(io.StringIO(HEADER + four + five))
        summary = groups["All pairs"]
        self.assertEqual(summary.coverage, {4: 1, 5: 1})
        self.assertEqual(summary.mismatches, {"strict": 1, "relaxed": 1})
        self.assertEqual(summary.relaxed, {"Yes": 2})
        self.assertEqual(summary.majority, {"Yes": 1, "No majority": 1})
        self.assertEqual(summary.situations["Music"]["missing"], 1)
        self.assertEqual(summary.situations["Food preferences"]["whatever"], 1)
        self.assertEqual(summary.exact["oh whatever yeah"], 1)
        self.assertEqual(summary.exact["whatever"], 1)
        # Only the four-vote item contributes loss, but all nine votes count.
        self.assertAlmostEqual(summary.loss_sum / 9, peer_loss(votes) * 4 / 9)

    def test_four_vote_tie_is_not_a_majority(self):
        four = pair(1, "Maybe", "Yes#Yes#No#No")
        summary = analyze(io.StringIO(HEADER + four))["All pairs"]
        self.assertEqual(summary.mismatches, {"strict": 0, "relaxed": 0})
        self.assertEqual(summary.relaxed_split, 1)
        self.assertEqual(summary.unanimous, 0)
        unanimous = pair(2, "OK", "No#No#No#No")
        self.assertEqual(analyze(io.StringIO(HEADER + unanimous))["All pairs"].unanimous, 1)

    def test_report_omits_free_text_and_handles_empty_groups(self):
        out = io.StringIO()
        with redirect_stdout(out):
            report(analyze(io.StringIO(HEADER + pair(1, "unique private sentence"))))
        self.assertNotIn("unique private", out.getvalue())
        self.assertNotIn("Maybe later?", out.getvalue())
        self.assertRegex(out.getvalue(), r"whatever\s+0\s+0\s+--")

    def test_bad_rows_do_not_disclose_text(self):
        item = pair(1, "hidden")
        for text in ("", HEADER, HEADER + item * 2, HEADER + "too\tfew\n",
                     HEADER + pair(1, "hidden", "Yes#No#Yes"),
                     HEADER + pair(1, "hidden", "Yes#No#Yes#No#Yes#No"),
                     HEADER + pair(1, "hidden", "Yes#No#Yes##Yes"),
                     HEADER + pair(1, "hidden", "Yes#No#Yes#hidden#Yes")):
            with self.subTest(length=len(text)), self.assertRaises(ValueError) as error:
                analyze(io.StringIO(text))
            self.assertNotIn("hidden", str(error.exception))


if __name__ == "__main__":
    unittest.main()
