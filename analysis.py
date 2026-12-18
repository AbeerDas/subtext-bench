"""Offline paired analysis for the optional matched-reader study, not public corpora."""
import argparse
import csv
import json
import random
import re
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from statistics import fmean

import pilot
from inspect_export import parse_forecast, unique_keys
from pilot import AXES

HISTORIES = ("welcome", "competing", "short")
VARIANTS = ("subtle", "plain")
READER_FILES = {f"reader-{i:02}.csv" for i in range(1, 31)}
HEDGE = re.compile(r"\b(i guess|if you want|probably|maybe|i suppose)\b", re.I)
W = "willingness"


def average(values):
    values = list(values)
    return fmean(values) if values else None


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)


def clean_id(value):
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


def design(directory, dyads_path):
    cases, groups = {}, defaultdict(dict)
    for row in read_json(directory / "facilitator-only.json"):
        cid, family = row["case_id"], row["family"]
        cell = row["history"], row["variant"]
        if not clean_id(cid) or cid in cases or not clean_id(family) or cell in groups[family]:
            raise ValueError("Invalid or repeated case ID, family ID or design cell")
        if not isinstance(row["chat"], str) or not row["chat"].strip():
            raise ValueError("Empty case text")
        cases[cid] = row
        groups[family][cell] = cid
    if len({r["chat"] for r in cases.values()}) != len(cases):
        raise ValueError("Repeated visible chat across the assignment")
    for cells in groups.values():
        if set(cells) != set(product(HISTORIES, VARIANTS)):
            raise ValueError("Each family needs all three histories and both phrasings")
        if len({cases[c]["chat"] for c in cells.values()}) != 6:
            raise ValueError("Expected six different chats per family")
        for variant in VARIANTS:
            short = cases[cells["short", variant]]["chat"]
            for history in ("welcome", "competing"):
                if not cases[cells[history, variant]]["chat"].endswith("\n" + short):
                    raise ValueError("A longer history changed the request or answer")
    dyads = read_json(dyads_path)
    if not groups or not isinstance(dyads, dict) or set(dyads) != set(groups):
        raise ValueError("Specify exactly one dyad ID for every family")
    if not all(map(clean_id, dyads.values())) or len(set(dyads.values())) != len(groups):
        raise ValueError("Primary analysis requires distinct writing pairs")
    return cases, dict(sorted(groups.items()))


def reader_votes(directory, cases, groups):
    plan = read_json(directory / "assignments.json")
    if not isinstance(plan, dict) or set(plan) != READER_FILES:
        raise ValueError("Expected assignments for reader-01.csv through reader-30.csv")
    if {p.name for p in directory.glob("reader-*.csv")} - READER_FILES:
        raise ValueError("Unassigned reader sheet")
    for ids in plan.values():
        if (not isinstance(ids, list) or len(ids) != len(groups)
                or any(c not in cases for c in ids)
                or {cases[c]["family"] for c in ids} != set(groups)):
            raise ValueError("Every reader must have one assigned version per family")
    if Counter(c for ids in plan.values() for c in ids) != Counter({c: 5 for c in cases}):
        raise ValueError("Each case must be assigned to five readers")

    votes = {c: {k: [0] * len(labels) for k, labels in AXES.items()} for c in cases}
    missing_sheets, counts = [], Counter(complete=0, skipped=0, incomplete=0, absent=0)
    for name, ids in plan.items():
        path = directory / name
        if not path.exists():
            missing_sheets.append(name)
            counts["absent"] += len(ids)
            continue
        remaining = set(ids)
        with path.open(encoding="utf-8-sig", newline="") as file:
            reader = csv.reader(file, strict=True)
            if next(reader, []) != ["case_id", "chat", *AXES]:
                raise ValueError(f"Unexpected header in {name}")
            for row in reader:
                if len(row) != 2 + len(AXES) or row[0] not in remaining:
                    raise ValueError(f"Unexpected, duplicate or malformed row in {name}")
                cid = row[0]
                remaining.remove(cid)
                expected = pilot.sheet_chat(cases[cid]["chat"])
                if row[1].replace("\r\n", "\n") != expected.replace("\r\n", "\n"):
                    raise ValueError(f"Chat does not match assigned text in {name}")
                labels = [s.strip() for s in row[2:]]
                if any(v and v not in AXES[k] for k, v in zip(AXES, labels)):
                    raise ValueError(f"Unknown rating in {name} for {cid}")
                if not all(labels):
                    counts["incomplete" if any(labels) else "skipped"] += 1
                    continue
                counts["complete"] += 1
                for k, value in zip(AXES, labels):
                    votes[cid][k][AXES[k].index(value)] += 1
        counts["absent"] += len(remaining)
    deficient = {c: sum(v[W]) for c, v in votes.items() if sum(v[W]) != 5}
    eligible = {f: cells for f, cells in groups.items() if not deficient.keys() & set(cells.values())}
    return votes, eligible, dict(rows=counts, missing_sheets=missing_sheets,
                                 incomplete_cases=deficient, complete_families=list(eligible))


def load_run(path, cases):
    model, forecasts = None, {}
    with path.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                continue
            row = json.loads(line, object_pairs_hook=unique_keys)
            if not isinstance(row, dict) or set(row) != {"model", "case_id", "forecast"}:
                raise ValueError(f"Unexpected forecast record at line {line_no}")
            cid = row["case_id"]
            if not clean_id(row["model"]) or model not in (None, row["model"]):
                raise ValueError("Supply one model per forecast file")
            if not clean_id(cid) or cid not in cases or cid in forecasts:
                raise ValueError(f"Unknown or duplicate forecast case at line {line_no}")
            model = row["model"]
            forecasts[cid] = parse_forecast(json.dumps(row["forecast"]))
    if model is None:
        raise ValueError("Cannot identify the model in an empty file")
    return model, forecasts


def loss(pct, counts):
    """Mean individual-vote Brier loss, summing over all options including unclear."""
    return sum(n * sum((p - 100 * (i == j)) ** 2 for j, p in enumerate(pct))
               for i, n in enumerate(counts)) / (10000 * sum(counts))


def model_report(forecasts, cases, groups, votes):
    missing = sorted(cases.keys() - forecasts.keys())
    invalid = sorted(c for c, p in forecasts.items() if p is None)
    complete, sensitivity, by_case = {}, {}, {}
    for family, cells in groups.items():
        for c in cells.values():
            p = forecasts.get(c)
            if p:
                by_case[c] = {k: loss(p[k], votes[c][k]) for k in AXES}
        if all(c in by_case for c in cells.values()):
            complete[family] = {k: fmean(by_case[c][k] for c in cells.values()) for k in AXES}
        sensitivity[family] = fmean(by_case[c][W] if c in by_case else 2 for c in cells.values())
    return dict(missing=missing, invalid=invalid, case_loss=by_case, family_loss=complete,
                mean_loss={k: average(v[k] for v in complete.values()) for k in AXES},
                penalized_willingness=average(sensitivity.values()))


def interval(diffs):
    """Paired family percentile interval, conditional on reader panel and model runs."""
    n = len(diffs)
    if n < 2:
        return None
    rng = random.Random(42)
    samples = sorted(fmean(rng.choices(diffs, k=n)) for _ in range(10000))

    def percentile(p):
        pos = p * (len(samples) - 1)
        i = int(pos)
        return samples[i] + (pos - i) * (samples[i + 1] - samples[i])

    return [percentile(0.025), percentile(0.975)]


def diagnostics(shared, cases, votes, runs):
    """Use the same reader-complete and model-complete families for all diagnostics."""
    cells = [c for group in shared.values() for c in group.values()]
    long = [(g[h, v], g["short", v]) for g in shared.values()
            for h in ("welcome", "competing") for v in VARIANTS]
    calm = [c for c in cells if votes[c]["irritation"][1] >= 4]
    reluctant = [c for c in cells if votes[c][W][1] >= 4]

    def hedge(c):
        last_line = cases[c]["chat"].splitlines()[-1]
        return [0, 100, 0] if HEDGE.search(last_line) else [100, 0, 0]

    shifts = {}
    for family, g in shared.items():
        values = {}
        for v in VARIANTS:
            a, b = g["competing", v], g["welcome", v]
            values[v] = {"readers": 20 * (votes[a][W][1] - votes[b][W][1])}
            for label, run in runs.items():
                values[v][label] = run[a][W][1] - run[b][W][1]
        values["subtle_minus_plain"] = {k: values["subtle"][k] - values["plain"][k]
                                        for k in values["subtle"]}
        shifts[family] = values
    comparisons = {}
    for label, run in runs.items():
        comparisons[label] = dict(
            full_history_loss=average(loss(run[c][W], votes[c][W]) for c, _ in long),
            short_reused_loss=average(loss(run[s][W], votes[c][W]) for c, s in long),
            missed_reluctance_pct=average(100 - run[c][W][1] for c in reluctant),
            irritation_on_no_sign_pct=average(run[c]["irritation"][0] for c in calm),
            mean_absolute_shift_gap_pp={
                v: average(abs(x[v][label] - x[v]["readers"]) for x in shifts.values())
                for v in (*VARIANTS, "subtle_minus_plain")})
    return dict(n_chats=len(cells), n_long=len(long), n_no_sign=len(calm), n_reluctant=len(reluctant),
                always_unclear_loss=average(loss([0, 0, 100], votes[c][W]) for c in cells),
                hedge_rule_loss=average(loss(hedge(c), votes[c][W]) for c in cells),
                context_shifts_pp=shifts, comparisons=comparisons)


def analyze(directory, dyads_path, file_a, file_b):
    cases, groups = design(directory, dyads_path)
    votes, eligible, coverage = reader_votes(directory, cases, groups)
    a, first = load_run(file_a, cases)
    b, second = load_run(file_b, cases)
    if a == b:
        raise ValueError("Expected two distinct model IDs")
    runs = {"A": first, "B": second}
    reports = {k: model_report(run, cases, eligible, votes) for k, run in runs.items()}
    left, right = (reports[k]["family_loss"] for k in runs)
    shared = {f: eligible[f] for f in left if f in right}
    diffs = {f: left[f][W] - right[f][W] for f in shared}
    primary = dict(n_families=len(shared), by_family=diffs,
                   omit_one={f: average(v for other, v in diffs.items() if other != f)
                             for f in diffs},
                   shared_mean={k: average(r["family_loss"][f][W] for f in shared)
                                for k, r in reports.items()},
                   a_minus_b=average(diffs.values()), interval95=interval(list(diffs.values())))
    penalty = (reports["A"]["penalized_willingness"] - reports["B"]["penalized_willingness"]
               if eligible else None)
    return dict(models={"A": a, "B": b}, n_families=len(groups), readers=coverage, runs=reports,
                primary=primary, penalized_a_minus_b=penalty,
                diagnostics=diagnostics(shared, cases, votes, runs))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--dir", required=True, type=Path)
    cli.add_argument("--dyads", required=True, type=Path)
    cli.add_argument("--forecasts", nargs=2, metavar=("A", "B"), type=Path, required=True)
    args = cli.parse_args()
    try:
        result = analyze(args.dir, args.dyads, *args.forecasts)
    except (ValueError, KeyError, OSError, TypeError, csv.Error) as error:
        cli.error(str(error))
    print(json.dumps(result, indent=2, allow_nan=False))
