"""Recreate the Circa replication audit offline. Print aggregate JSON only."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter, defaultdict
from pathlib import Path

import circa_baseline as baseline
from public_circa import COLUMNS, RELAXED, decode, iter_circa, winner

# Matched splits from Louis et al. (2020), PDF p. 6, in train/dev/test order.
SPLITS = {"strict": (18574, 6192, 6192), "relaxed": (19795, 6599, 6599)}
MISSING = "No majority"


def agreement(panels):
    """Fleiss' kappa for equal-sized five-vote panels only."""
    full = [Counter(v) for v in panels if len(v) == 5]
    if not full:
        return None
    pooled = Counter()
    for counts in full:
        pooled.update(counts)
    observed = sum(n * (n - 1) for c in full for n in c.values()) / (20 * len(full))
    expected = sum((n / (5 * len(full))) ** 2 for n in pooled.values())
    return dict(observed=observed, kappa=(observed - expected) / (1 - expected)
                if expected < 1 else None)


def expected_overlap(keys, train, test):
    """Expected test rows with a training match under a uniform row split."""
    sizes = Counter(keys)
    total = sum(sizes.values())
    if train < 0 or test <= 0 or train + test > total:
        raise ValueError("Invalid split sizes")
    fraction = 0.0
    for k, groups in Counter(sizes.values()).items():
        # Given one test member, all k-1 siblings must avoid the train set.
        miss = 1.0
        for j in range(1, k):
            miss *= max(0, total - train - j) / (total - j)
        fraction += groups * k * (1 - miss) / total
    return dict(fraction=fraction, rows=test * fraction)


def labels(rows, panels, mode):
    field = "goldstandard1" if mode == "strict" else "goldstandard2"
    if mode == "relaxed":
        panels = [[RELAXED.get(v, v) for v in vs] for vs in panels]
    predicted = [winner(Counter(vs)) for vs in panels]
    gold = [MISSING if row[field].strip() in ("NA", "N/A") else decode(row[field], line)
            for line, row in enumerate(rows, 2)]
    eligible = [i for i, y in enumerate(predicted) if y not in (MISSING, "Unsure", "Other")]
    result = dict(majorities=Counter(predicted), mismatches=sum(a != b for a, b in zip(predicted, gold)),
                  four_vote_labels=Counter(y for y, vs in zip(predicted, panels) if len(vs) == 4),
                  five_vote_agreement=agreement(panels), eligible=len(eligible),
                  eligible_five_votes=sum(len(panels[i]) == 5 for i in eligible))
    train, dev, test = SPLITS[mode]
    if len(eligible) == train + dev + test:
        questions = [(rows[i]["context"], rows[i]["question-X"]) for i in eligible]
        inputs = [(q, rows[i]["answer-Y"]) for q, i in zip(questions, eligible)]
        result["expected_overlap"] = dict(train=train, test=test,
                                        question=expected_overlap(questions, train, test),
                                        full_input=expected_overlap(inputs, train, test))
    return result, predicted


def group_stats(keys, contexts):
    counts = Counter()
    settings = defaultdict(set)
    for key, context in zip(keys, contexts):
        counts[key] += 1
        settings[key].add(context)
    shared = [counts[key] for key in counts if len(settings[key]) > 1]
    return dict(distinct=len(counts), shared_keys=len(shared), shared_rows=sum(shared),
                largest=max(counts.values()))


def repetitions(rows, strict, relaxed):
    contexts = [r["context"] for r in rows]
    questions = [r["question-X"] for r in rows]
    answers = [r["answer-Y"] for r in rows]
    families = Counter(zip(contexts, questions))
    groups = defaultdict(list)
    for i, key in enumerate(zip(contexts, questions, answers)):
        groups[key].append(i)
    repeated = [g for g in groups.values() if len(g) > 1]
    copies = Counter(tuple(row[c] for c in COLUMNS[1:]) for row in rows)
    result = dict(question=group_stats(questions, contexts), answer=group_stats(answers, contexts),
                  pair=group_stats(zip(questions, answers), contexts), families=len(families),
                  family_sizes=Counter(families.values()), inputs=len(groups),
                  repeated_inputs=len(repeated), repeated_rows=sum(map(len, repeated)),
                  identical_except_id_pairs=sum(n * (n - 1) // 2 for n in copies.values()))
    for mode, values in (("strict", strict), ("relaxed", relaxed)):
        sets = [{values[i] for i in g} for g in repeated]
        result[mode] = dict(conflicts=sum(len(s) > 1 for s in sets),
                            including_missing=sum(len(s) > 1 and MISSING in s for s in sets))
    return result


def blocking(rows):
    # Index both question forms. Follow chains for uncertainty clusters only.
    index = defaultdict(list)
    for i, row in enumerate(rows):
        for key in row.keys:
            index[key].append(i)
    shared = {k for k, ids in index.items() if len({rows[i].context for i in ids}) > 1}
    components = [None] * len(rows)
    for start in range(len(rows)):
        if components[start] is not None:
            continue
        stack = [start]
        while stack:
            i = stack.pop()
            if components[i] is None:
                components[i] = start
                for key in rows[i].keys:
                    stack.extend(index.pop(key, ()))

    removed, answer_matches = [], 0
    for train, test in baseline.folds(rows):
        removed.append(len(rows) - len(train) - len(test))
        answers = {row.answer for row in train}
        answer_matches += sum(row.answer in answers for row in test)
    return dict(clusters=group_stats(components, (r.context for r in rows)),
                missing_canonical=sum(not r.canonical for r in rows),
                shared_before=sum(bool(r.keys & shared) for r in rows),
                folds=len(removed), excluded=sum(removed), minimum=min(removed),
                maximum=max(removed), answer_matches_after=answer_matches)


def audit(data):
    source = io.StringIO(data.decode("utf-8-sig"), newline="")
    rows, panels = zip(*iter_circa(source))
    strict, first = labels(rows, panels, "strict")
    relaxed, second = labels(rows, panels, "relaxed")
    source.seek(0)
    return dict(sha256=hashlib.sha256(data).hexdigest(), rows=len(rows),
                panel_sizes=Counter(map(len, panels)), votes=sum(map(len, panels)),
                other_votes=sum(v.count("Other") for v in panels),
                other_rows=sum("Other" in v for v in panels), strict=strict, relaxed=relaxed,
                repetitions=repetitions(rows, first, second), blocking=blocking(baseline.load(source)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("tsv", type=Path)
    args = cli.parse_args()
    try:
        print(json.dumps(audit(args.tsv.read_bytes()), indent=2))
    except (OSError, ValueError, csv.Error) as error:
        cli.error(str(error))
