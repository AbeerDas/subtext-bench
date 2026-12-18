"""Replay a complete private forecast file. Report aggregates, never source rows."""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
from random import Random
from statistics import fmean

import external
from forecast_task import parse, prompt
from local_probe import permutations
from study_cases import TASKS, cases, stamp


def average(xs):
    xs = list(xs)
    return fmean(xs) if xs else None


def loss(p, counts):
    if p is None:
        return 2.
    if (len(p) != len(counts) or any(not math.isfinite(x) or x < 0 for x in p)
            or abs(sum(p) - 1) > 1e-5 or not sum(counts)):
        raise ValueError("Expected a probability vector and votes")
    # Equivalent to mean squared distance from actual one-hot votes.
    return 1 + sum(x*x for x in p) - 2 * sum(x*y for x, y in zip(p, counts)) / sum(counts)


def parts(rows, key):
    result = defaultdict(list)
    for row in rows:
        result[key(row)].append(row)
    return result


def primary(row, p):
    return loss(p, row.counts)


def score_view(rows, ps):
    values = [primary(r, ps[r.key]) for r in rows if ps[r.key] is not None]
    bad = len(rows) - len(values)
    return dict(n=len(rows), invalid=bad, valid_only=average(values),
                loss=(sum(values) + 2 * bad) / len(rows))


def top(xs):
    return xs.index(max(xs)) if xs.count(max(xs)) == 1 else None


def pair_check(rows, forecasts):
    results = []
    missing = 0
    for unit in parts(rows, lambda r: r.unit).values():
        a, b = unit
        if (a.views['full']['Y'] != b.views['full']['Y']
                or a.views['full']['context'] != b.views['full']['context']
                or a.views['full']['X'] == b.views['full']['X']):
            raise ValueError("Bad contrast")
        p, q = forecasts[a.key], forecasts[b.key]
        if p is None or q is None:
            missing += 1
            continue
        midpoint = [(x+y)/2 for x, y in zip(p, q)]
        matched = (primary(a,p) + primary(b,q)) / 2
        swapped = (primary(a,q) + primary(b,p)) / 2
        pooled = (primary(a,midpoint) + primary(b,midpoint)) / 2
        truth = [top(r.counts) if max(r.counts) > sum(r.counts)/2 else None for r in unit]
        flipped = set(truth) == {0, 1}
        stable = truth[0] is not None and truth[0] == truth[1]
        results.append(dict(swap=swapped-matched, pool=pooled-matched,
                            flip=flipped, stable=stable, both=[top(p),top(q)] == truth,
                            same_votes=a.counts == b.counts, tv=sum(abs(x-y) for x,y in zip(p,q))/2))
    return dict(complete=len(results), excluded=missing, swap=average(r['swap'] for r in results),
                pool=average(r['pool'] for r in results),
                reversals=sum(r['flip'] for r in results),
                both_reversed=sum(r['both'] and r['flip'] for r in results),
                same_majority=sum(r['stable'] for r in results),
                both_stable=sum(r['stable'] and r['both'] for r in results),
                identical_panels=sum(r['same_votes'] for r in results),
                same_vote_tv=average(r['tv'] for r in results if r['same_votes']))


def bootstrap(rows, delta, draws=10000):
    """Stratified by setting for pairs, subtype for CEI, writer blocks for CSC."""
    units = parts(rows, lambda r: r.unit)
    sizes = {len(x) for x in units.values()}
    if len(sizes) != 1:
        raise ValueError("Bootstrap requires equal-size units")
    strata = defaultdict(list)
    for block in units.values():
        labels = {r.group for r in block}
        strata[tuple(sorted(labels))].append(fmean(delta[r.key] for r in block))
    rng = Random(42)
    boot = sorted(sum(sum(rng.choices(v, k=len(v))) for v in strata.values()) / len(units)
                  for _ in range(draws))
    return [boot[int(draws*.025)], boot[math.ceil(draws*.975)-1]]


def analyze(task, rows, views, draws=10000):
    ids = {r.key for r in rows}
    if len(rows) != len(ids) or any(set(ps) != ids for ps in views.values()):
        raise ValueError("Incomplete or duplicate cases")
    groups = parts(rows, lambda r: r.group)
    def scores(group):
        return {v: score_view(group, ps) for v, ps in views.items()}
    result = dict(views=scores(rows), groups={name:scores(group) for name,group in groups.items()})
    full = views["full"]
    if 'answer' in views:
        answer = views["answer"]
        deltas = {r.key:primary(r,full[r.key])-primary(r,answer[r.key]) for r in rows}
        valid = [v for k,v in deltas.items() if full[k] is not None and answer[k] is not None]
        result.update(delta=fmean(deltas.values()), valid_delta=average(valid),
                      common_valid=len(valid), interval=bootstrap(rows, deltas, draws))
    if task in ("pairs", "contrast"):
        result["paired"] = pair_check(rows,full)
        if task == "contrast":
            result["by_screen"] = {g:pair_check(block,full) for g,block in groups.items()}
    if task == "cei":
        # Exploratory confidence diagnostic. A tied top choice shares credit equally.
        choices = []
        for r in rows:
            p = full[r.key]
            if p is not None:
                at_max = [c/sum(r.counts) for c, value in zip(r.counts, p) if value == max(p)]
                choices.append((max(p), fmean(at_max)))
        result["confidence"] = dict(valid=len(choices), predicted=average(x for x,y in choices),
                                    observed=average(y for x,y in choices))
    if task == "csc":
        lo = [full[r.key][0] for r in rows if r.counts[0] <= 1 and full[r.key] is not None]
        hi = [full[r.key][1] for r in rows if r.counts[0] >= 3 and full[r.key] is not None]
        result["sarcasm"] = dict(low_n=len(lo), overcall=average(lo), high_n=len(hi),
                                 miss=average(hi), ties=sum(r.counts[0]==2 for r in rows))
    return result


def explicit(task, rows, raw, views):
    predictions = {}
    for v in views:
        predictions[v] = {}
        for r in rows:
            values = parse(raw[stamp(prompt(task, r, v))], len(r.options))
            predictions[v][r.key] = [x/100 for x in values] if values else None
    return predictions


def restricted(rows, path):
    records = {}
    for line in path.read_text().splitlines():
        obj = json.loads(line, object_pairs_hook=external._unique)
        if obj['id'] in records:
            raise ValueError("Duplicate local row")
        records[obj['id']] = obj['results']
    if set(records) != {r.key for r in rows}:
        raise ValueError("Local coverage incomplete")
    estimates = {v:{} for v in rows[0].views}
    order_tv, mass = [], []
    for r in rows:
        for view in estimates:
            left, right = records[r.key][view]
            for out, order in zip((left, right), permutations(len(r.options))):
                if out['prompt'] != stamp(r.choice_text(view, order)) or not 0 <= out['mass'] <= 1.00001:
                    raise ValueError("Wrong local prompt or probability mass")
                primary(r, out['p'])
                if view == "full":
                    mass.append(out['mass'])
            p, q = left['p'], right['p']
            estimates[view][r.key] = [(x+y)/2 for x,y in zip(p,q)]
            if view == "full":
                order_tv.append(sum(abs(x-y) for x,y in zip(p,q))/2)
    return estimates, dict(order_tv=fmean(order_tv), letter_mass=fmean(mass))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("task", choices=TASKS)
    cli.add_argument("source", type=Path)
    cli.add_argument("responses", type=Path)
    cli.add_argument("--local-letters", action="store_true")
    args = cli.parse_args()
    rows = cases(args.task, args.source)
    if args.local_letters:
        ps, extra = restricted(rows, args.responses)
    else:
        jobs, _ = external.build_plan(args.task, args.source)
        raw = external.import_responses(args.responses, jobs)
        views = ['full'] if args.task=='smoke' else rows[0].views
        ps, extra = explicit(args.task, rows, raw, views), {}
    print(json.dumps(dict(**analyze(args.task, rows, ps), **extra), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
