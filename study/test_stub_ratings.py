"""Checks that stub ratings follow the reading design and can't be mistaken for data or land in results/."""
import json
import random
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from study import power, ratings, stub_ratings

ROOT = Path(__file__).resolve().parent.parent


class AssignReaders(unittest.TestCase):
    def check_design(self, families, per_version, per_reader):
        loads = stub_ratings.assign_readers(families, per_version, per_reader, random.Random(1))
        slots = Counter(pair for load in loads for pair in load)
        self.assertEqual(set(slots.values()), {per_version})
        self.assertEqual(set(slots), {(f, v) for f, versions in families.items() for v in versions})
        self.assertEqual({len(load) for load in loads}, {per_reader})
        for load in loads:
            self.assertEqual(len({family for family, _ in load}), len(load))
        return loads

    def test_pilot_and_main_shapes(self):
        three = ["welcome", "burden", "none"]
        pilot = self.check_design({f"f{i}": three for i in range(20)}, 15, 20)
        self.assertEqual(len(pilot), 45)
        main = {f"f{i:03}": three + (["irrelevant"] if i < 50 else []) for i in range(150)}
        self.assertEqual(len(self.check_design(main, 15, 50)), 150)

    def test_refuses_a_design_that_cant_be_dealt(self):
        with self.assertRaises(ValueError):
            stub_ratings.assign_readers({"a": ["welcome", "burden", "none"]}, 5, 4, random.Random(1))
        with self.assertRaises(ValueError):
            stub_ratings.assign_readers({"a": ["welcome", "burden", "none"], "b": ["welcome"]}, 2, 8,
                                        random.Random(1))


class Families(unittest.TestCase):
    def test_kinds_and_irrelevant_versions_follow_the_design(self):
        for phase in power.DESIGNS:
            families = stub_ratings.stub_families(phase)
            design = power.DESIGNS[phase]
            self.assertEqual(Counter(f["kind"] for f in families), design["kinds"])
            self.assertEqual(sum("irrelevant" in f["versions"] for f in families), design["irrelevant"])
            self.assertTrue(all(f["family"].startswith("STUB-") for f in families))
        main = stub_ratings.stub_families("main")
        self.assertEqual(Counter(f["kind"] for f in main if "irrelevant" in f["versions"]),
                         {"hedged": 33, "plain": 10, "refusal": 7})
        self.assertEqual(Counter(f["setting"] for f in main), {"personal": 100, "workplace": 50})


class Generate(unittest.TestCase):
    def test_marked_stub_everywhere_and_valid(self):
        data = stub_ratings.generate("pilot")
        self.assertIs(data["stub"], True)
        self.assertIn("STUB", data["notice"])
        self.assertIs(ratings.validate(data), data)
        ids = [f["family"] for f in data["families"]] + [r["reader"] for r in data["readers"]]
        self.assertTrue(all(i.startswith("STUB-") for i in ids))
        self.assertEqual((len(data["readers"]), len(data["ratings"])), (45, 900))

    def test_holds_no_text_beyond_ids_and_labels(self):
        data = stub_ratings.generate("pilot")
        labels = {label for options in ratings.AXES.values() for label in options}
        for vote in data["ratings"]:
            self.assertTrue({vote[k] for k in ratings.AXES} <= labels)
            self.assertEqual(set(vote), ratings.RATING_FIELDS)

    def test_main_size_and_seeds(self):
        main = stub_ratings.generate("main")
        self.assertEqual((len(main["readers"]), len(main["ratings"])), (150, 7500))
        self.assertEqual(stub_ratings.generate("pilot", 3), stub_ratings.generate("pilot", 3))
        self.assertNotEqual(stub_ratings.generate("pilot", 3)["ratings"], stub_ratings.generate("pilot", 4)["ratings"])

    def test_the_analysis_reads_it(self):
        report = ratings.summary(stub_ratings.generate("main"))
        self.assertGreater(report["shift"]["mean"], 0)
        self.assertTrue(report["left_out"])
        self.assertTrue(all(line.startswith("STUB  ") for line in ratings.render(report)))


class Write(unittest.TestCase):
    def test_writes_once_and_reads_back(self):
        data = stub_ratings.generate("pilot")
        with tempfile.TemporaryDirectory() as folder:
            path = stub_ratings.write(data, Path(folder) / "STUB-pilot.json")
            self.assertEqual(ratings.load(path), data)
            with self.assertRaises(FileExistsError):
                stub_ratings.write(data, path)

    def test_refuses_names_places_and_real_files(self):
        data = stub_ratings.generate("pilot")
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, "STUB"):
                stub_ratings.write(data, Path(folder) / "pilot.json")
            with self.assertRaisesRegex(ValueError, "Only stub"):
                stub_ratings.write(dict(data, stub=False), Path(folder) / "STUB-pilot.json")
        for place in ("results/runs", "Results", "private-data/writer", "PRIVATE-DATA"):
            with self.subTest(place), self.assertRaisesRegex(ValueError, "never go inside"):
                stub_ratings.write(data, ROOT / place / "STUB-pilot.json")
        self.assertFalse(any("STUB" in p.name for p in (ROOT / "results").rglob("*")))


class Command(unittest.TestCase):
    def test_prints_only_stub_lines(self):
        done = subprocess.run([sys.executable, "-B", "-m", "study.stub_ratings"], cwd=ROOT, capture_output=True,
                              text=True, check=True)
        lines = done.stdout.splitlines()
        self.assertTrue(lines and all(line.startswith("STUB  ") for line in lines))

    def test_writes_through_its_entry_point(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "STUB-main.json"
            subprocess.run([sys.executable, "-B", "-m", "study.stub_ratings", "--phase", "main", "--out", str(path)],
                           cwd=ROOT, capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["phase"], "main")


if __name__ == "__main__":
    unittest.main()
