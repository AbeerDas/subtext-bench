import json
import unittest
from collections import Counter
from dataclasses import replace

import answer_order as ao
from forecast_task import prompt
from study_cases import Case, EMOTIONS


def circa_rows():
    rows = []
    for setting in range(3):
        for pair in range(16):
            for side in range(2):
                key = f"{setting}-{pair}-{side}"
                rows.append(Case(key, f"setting{setting}", f"{setting}-{pair}",
                                 {"full": {"context": "c", "X": f"q{side}", "Y": "a"}},
                                 "How will X interpret Y's answer to X's question?", ao.CIRCA_OPTIONS,
                                 (1, 2, 0, 0, 0, 0, 0, 0)))
    return rows


class Orders(unittest.TestCase):
    def test_counts(self):
        self.assertEqual(len(ao.orders(8)), 16)
        self.assertEqual(len(set(ao.orders(8))), 16)
        self.assertEqual(ao.orders(2), [(0, 1), (1, 0)])

    def test_identity_is_original(self):
        for row in circa_rows()[:4]:
            self.assertEqual(ao.ordered_prompt("pairs", row, "full", tuple(range(8))), prompt("pairs", row, "full"))

    def test_round_trip(self):
        row = circa_rows()[0]
        truth = [40, 30, 10, 5, 5, 4, 3, 3]
        for order in ao.orders(8):
            text = ao.ordered_prompt("pairs", row, "full", order)
            shown = text.split("in this order: ", 1)[1].split(".", 1)[0].split(", ")
            listed = [ao.CIRCA_OPTIONS[k] for k in order]
            self.assertEqual(", ".join(shown), ", ".join(listed))
            answer = json.dumps([truth[k] for k in order])
            self.assertEqual(ao.decode(answer, order), truth)
        self.assertIsNone(ao.decode("[1,2]", ao.orders(8)[3]))

    def test_cei_options(self):
        row = Case("k", "passive-aggression", "k", {"full": {"utterance": "u"}},
                   "Which primary emotion would a reader attribute to the speaker?", EMOTIONS, (1, 0, 0, 0, 2, 0, 0, 0))
        order = ao.orders(8)[5]
        text = ao.ordered_prompt("cei", row, "full", order)
        self.assertIn(", ".join(EMOTIONS[k] for k in order), text)

    def test_balanced_pairs_share_and_vote_blind(self):
        rows = circa_rows()
        assigned = ao.assign("pairs", rows)
        for setting in range(3):
            used = Counter(assigned[f"{setting}-{p}-0"] for p in range(16))
            self.assertEqual(set(used.values()), {1})
        for row in rows:
            self.assertEqual(assigned[row.key], assigned[row.unit + "-0"])
        recounted = [replace(r, counts=(0, 0, 3, 0, 0, 0, 0, 0)) for r in reversed(rows)]
        self.assertEqual(ao.assign("pairs", recounted), assigned)


if __name__ == "__main__":
    unittest.main()
