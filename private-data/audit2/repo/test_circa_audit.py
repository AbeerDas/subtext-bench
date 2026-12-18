"""Offline checks using only fabricated rows."""
import csv
import io
import itertools
import json
import unittest

from circa_audit import agreement, audit, expected_overlap
from public_circa import COLUMNS


class AuditTests(unittest.TestCase):
    def test_uniform_expectation(self):
        keys = "aaabbcd"
        # Enumerate every assignment of two train and two test indices.
        hits = []
        for train in itertools.combinations(range(len(keys)), 2):
            seen = {keys[i] for i in train}
            for test in itertools.combinations(set(range(len(keys))) - set(train), 2):
                hits.append(sum(keys[i] in seen for i in test))
        result = expected_overlap(keys, 2, 2)
        self.assertAlmostEqual(result["rows"], sum(hits) / len(hits))
        self.assertAlmostEqual(result["fraction"], result["rows"] / 2)
        self.assertEqual(expected_overlap("aaa", 2, 1)["rows"], 1)
        with self.assertRaises(ValueError):
            expected_overlap("abc", 2, 2)

    def test_agreement(self):
        # Both panels have four matching pairs out of ten, with balanced marginals.
        result = agreement(["aaabb", "bbbaa", "aaaa"])
        self.assertAlmostEqual(result["observed"], .4)
        self.assertAlmostEqual(result["kappa"], -.2)
        self.assertIsNone(agreement(["aaaa"]))
        self.assertIsNone(agreement(["aaaaa"])["kappa"])

    def test_audit(self):
        out = io.StringIO()
        writer = csv.writer(out, delimiter="\t")
        writer.writerow(COLUMNS)
        yes = ["yes#yes#yes#yes#yes", "yes", "yes"]
        split = ["yes#yes#probably yes / sometimes yes#other", "NA", "yes"]
        rows = [
            ["first", "alpha", "", "secret", *yes],
            ["first", "alpha", "", "secret", *yes],
            ["first", "alpha", "", "secret", *split],
            ["second", "BETA", "Alpha?", "another", *yes],
            ["third", "beta", "", "secret", *yes],
            ["third", "gamma", "", "different", *yes],
        ]
        for i, row in enumerate(rows):
            writer.writerow([i, *row])
        result = audit(out.getvalue().encode())
        self.assertNotIn("secret", json.dumps(result))
        self.assertEqual(result["votes"], 29)
        self.assertEqual(result["strict"]["eligible"], 5)
        self.assertEqual(result["relaxed"]["eligible"], 6)
        self.assertEqual(result["strict"]["mismatches"], 0)
        self.assertEqual(result["relaxed"]["mismatches"], 0)
        self.assertNotIn("expected_overlap", result["strict"])
        repeats = result["repetitions"]
        self.assertEqual(repeats["identical_except_id_pairs"], 1)
        self.assertEqual(repeats["strict"]["including_missing"], 1)
        self.assertEqual(repeats["relaxed"]["conflicts"], 0)
        self.assertEqual(repeats["answer"]["shared_rows"], 4)
        # Alpha and beta are connected transitively, but blocking is direct.
        block = result["blocking"]
        self.assertEqual(block["clusters"]["largest"], 5)
        self.assertEqual(block["clusters"]["distinct"], 2)
        self.assertEqual(block["excluded"], 6)
        self.assertEqual(block["answer_matches_after"], 4)


if __name__ == "__main__":
    unittest.main()
