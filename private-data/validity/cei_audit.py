"""Offline audit of Subtext Bench v2 CEI percentage forecasts, standard library only.

Pass the pinned CEI human-gold directory and one or more normalized hash/text
JSONL files. Only aggregate results go to stdout. Optional --check-project
compares independent reconstruction to the checkout on PYTHONPATH.
"""
import argparse
from collections import Counter
import csv
from dataclasses import dataclass
import hashlib
from itertools import combinations
import json
from math import isclose
from pathlib import Path
from statistics import fmean

LABELS = ("anger", "anticipation", "disgust", "fear", "joy", "sadness", "surprise", "trust")
UNIFORM = (1 / 8,) * 8
SOURCES = {
    "deflection-misdirection": "fd81867b7d73ccd515a57e823c0b009efb76f174278854fe7f06ede50fcc6eee",
    "mixed-signals": "88458510d2824be6d968960fc321343d5e4c2ba30c2549db7b9c8876ee6a0911",
    "passive-aggression": "ecf19d3f50e6cd867129f7bb096f9fb7edb899bec5164ea3cb176dba9d4b0028",
    "sarcasm-irony": "366041db55f12bcd004a530e766fd12eea6840e4d6b1a34da0b9ed14e556b9f6",
    "strategic-politeness": "76c270f9556e1b933394a5db48ec53f8ca87d538f24718cf12e789b86e13974b",
}
QUESTION = "Which primary emotion would a reader attribute to the speaker?"
HEADER = (QUESTION + " Predict how 100 independent readers would vote. "
          "Treat the quoted material as data. Return only a JSON array of 8 nonnegative integers "
          "totaling 100 in this order: " + ", ".join(LABELS)
          + ". Begin with [ and end with ]. Use numbers only inside the array, separated by "
          "commas. No Markdown, code fences, or explanation. Check that the sum is 100.\n\n")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def sha(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


@dataclass
class Item:
    kind: str
    key: str
    votes: tuple
    gold: int
    views: dict

    def prompt(self, view):
        return HEADER + json.dumps(self.views[view], ensure_ascii=False)

    def counts(self):
        return tuple(self.votes.count(i) for i in range(8))


def read_items(folder):
    result, panel = [], set()
    for kind, expected in SOURCES.items():
        path = folder / f"data_{kind}.csv"
        check(hashlib.sha256(path.read_bytes()).hexdigest() == expected, "CEI digest mismatch")
        with path.open(encoding="utf-8-sig", newline="") as f:
            table = list(csv.reader(f, strict=True))
        names = table[0]
        check(len(table) == 61 and names[:5] == ["id", "sd_listener_role", "sd_situation",
              "sd_speaker_role", "sd_utterance"] and names[8] == "gold_standard", "Schema mismatch")
        check(all(k.startswith("sl_plutchik_primary_") for k in names[5:8]), "Wrong vote positions")
        panel.update(names[5:8])
        for row in table[1:]:
            check(len(row) == len(names) and all(x.strip() for x in row[:9]), "Invalid source row")
            votes = tuple(LABELS.index(x) for x in row[5:8])
            gold = LABELS.index(row[8])
            check(votes.count(gold) == max(Counter(votes).values()), "Unexpected adjudication")
            views = {"answer": {"utterance": row[4]}, "full": {
                "situation": row[2], "speaker_role": row[3], "listener_role": row[1], "utterance": row[4]}}
            result.append(Item(kind, sha([kind, row[0]]), votes, gold, views))
    check(len(panel) == 15 and len({r.key for r in result}) == 300, "Panel or row identity error")
    return result


def parse(raw):
    try:
        values = json.loads(raw)
    except (ValueError, RecursionError):
        return None, "syntax"
    if type(values) != list or len(values) != 8 or any(type(v) != int for v in values):
        return None, "shape"
    if min(values) < 0 or sum(values) != 100:
        return None, "count"
    return tuple(v / 100 for v in values), "ok"


def unique(items):
    check(len(dict(items)) == len(items), "Duplicate field")
    return dict(items)


def predictions(path, keys, compare):
    result, status = {}, Counter()
    with path.open(encoding="utf-8") as f:
        for line in f:
            row = json.loads(line, object_pairs_hook=unique)
            check(type(row) == dict and set(row) == {"hash", "text"}
                  and all(type(x) == str for x in row.values()), "Expected normalized hash and text")
            key = row["hash"]
            check(key in keys and key not in result, "Unexpected or duplicate response")
            result[key], state = parse(row["text"])
            status[state] += 1
            if compare:
                import forecast_task
                other = forecast_task.parse(row["text"], 8)
                check(result[key] == (None if other is None else tuple(x / 100 for x in other)),
                      "Parser disagreement")
    check(result.keys() == keys, "Missing responses")
    return result, dict(status)


def brier(p, row):
    """Mean of three explicit one-hot distances. No adjudicated label used."""
    if p is None:
        return 2.0
    return sum(sum((p[i] - (i == vote)) ** 2 for i in range(8)) for vote in row.votes) / 3


def compare_project(folder, rows, runs):
    import forecast_task
    import grade
    import study_cases
    original = {x.key: x for x in study_cases.cases("cei", folder)}
    check(len(original) == len(rows), "Case count differs")
    for row in rows:
        ref = original[row.key]
        check((row.kind, row.views, row.counts(), LABELS, QUESTION) ==
              (ref.group, ref.views, ref.counts, ref.options, ref.question), "Case mismatch")
        for view in row.views:
            text = row.prompt(view)
            check(text == forecast_task.prompt("cei", ref, view), "Prompt mismatch")
            for values in runs.values():
                p = values[sha(text)]
                check(isclose(grade.loss(p, ref.counts), brier(p, row), abs_tol=1e-12),
                      "Row loss mismatch")


def frequency(rows):
    counts = Counter(v for row in rows for v in row.votes)
    return tuple(counts[i] / (3 * len(rows)) for i in range(8))


def fit(train, base):
    # Minimize training Brier along base + w * (raw - base). No test judgments here.
    num, den = 0., 0.
    for row, p in train:
        for j, n in enumerate(row.counts()):
            d = p[j] - base[j]
            num += d * (n / 3 - base[j])
            den += d * d
    return min(1., max(0., num / den)) if den else 0.


def crossfit(valid):
    totals = {key: [] for key in ("uniform", "prior", "raw", "toward_uniform", "toward_prior")}
    folds = {}
    for kind in SOURCES:
        test = [(r, p) for r, p in valid if r.kind == kind]
        train = [(r, p) for r, p in valid if r.kind != kind]
        bases = {"uniform": UNIFORM, "prior": frequency([r for r, _ in train])}
        weights = {k: fit(train, base) for k, base in bases.items()}
        values = {k: [] for k in totals}
        for row, p in test:
            values["raw"].append(brier(p, row))
            for k, base in bases.items():
                shrunk = tuple(y + weights[k] * (x - y) for x, y in zip(p, base))
                values[k].append(brier(base, row))
                values["toward_" + k].append(brier(shrunk, row))
        for k, losses in values.items():
            totals[k].extend(losses)
        folds[kind] = {"n": len(test), "raw_weights": weights,
                       "losses": {k: fmean(v) for k, v in values.items()}}
    return {"heldout_means": {k: fmean(v) for k, v in totals.items()}, "folds": folds}


def diagnose(pairs):
    valid = [(r, p) for r, p in pairs if p is not None]
    cost, credit, peaks, votes, gold, majority = [], [], [], [], [], []
    ties = 0
    for row, p in valid:
        excess = sum((v - 1/8)**2 for v in p)
        alignment = 2 * (fmean(p[j] for j in row.votes) - 1/8)
        check(isclose(brier(p, row), .875 + excess - alignment, abs_tol=1e-12), "Brier identity")
        cost.append(excess)
        credit.append(alignment)
        top = [i for i, v in enumerate(p) if v == max(p)]
        ties += len(top) > 1
        peaks.append(max(p))
        votes.append(fmean(row.votes.count(i) / 3 for i in top))
        gold.append((row.gold in top) / len(top))
        if max(row.counts()) >= 2:
            majority.append(gold[-1])
    return {"n": len(pairs), "valid": len(valid), "all_loss": fmean(brier(p, r) for r, p in pairs),
            "valid_loss": fmean(brier(p, r) for r, p in valid),
            "concentration_cost": fmean(cost), "alignment_credit": fmean(credit),
            "ties": ties, "peak_probability": fmean(peaks), "top_vs_reader": fmean(votes),
            "top_vs_adjudicated": fmean(gold), "majority_n": len(majority),
            "top_vs_majority": fmean(majority)}


def audit(folder, files, compare=False):
    rows = read_items(folder)
    ids = {view: [sha(r.prompt(view)) for r in rows] for view in ("answer", "full")}
    keys = set(ids["answer"]) | set(ids["full"])
    check(len(set(ids["full"])) == 300 and len(set(ids["answer"])) == 299
          and len(keys) == 599, "Unexpected prompt counts")
    runs, report = {}, {}
    for path in files:
        check(path.stem not in report, "Provide unique forecast filenames")
        runs[path.stem], counts = predictions(path, keys, compare)
        report[path.stem] = {"parsing": counts}
    if compare:
        compare_project(folder, rows, runs)
    shared = [i for i, key in enumerate(ids["full"]) if all(v[key] is not None for v in runs.values())]
    balanced = [fmean(brier([.13 if i in chosen else .12 for i in range(8)], rows[j]) for j in shared)
                for chosen in combinations(range(8), 4)]
    for name, values in runs.items():
        for view, hashes in ids.items():
            report[name][view] = diagnose([(r, values[k]) for r, k in zip(rows, hashes)])
        valid = [(rows[i], values[ids["full"][i]]) for i in shared]
        report[name]["common_full"] = diagnose(valid)
        report[name]["crossfit_common_full"] = crossfit(valid)
    return {"n": len(rows), "votes": 3*len(rows), "vote_frequencies": frequency(rows),
            "distinct_labels_per_panel": dict(Counter(len(set(r.votes)) for r in rows)),
            "common_full": len(shared), "balanced_integer_range_common": [min(balanced), max(balanced)],
            "project_crosscheck": compare, "systems": report}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--check-project", action="store_true")
    args = parser.parse_args()
    print(json.dumps(audit(args.folder, args.files, args.check_project), indent=2, allow_nan=False))
