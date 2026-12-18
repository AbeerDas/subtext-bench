"""Paired gaps, Holm families, rank sets, equivalence and power for scores already worked out.

Every function takes per-row scores or forecasts the caller computed, such as grade.primary losses,
and never reads model answers or source rows. Lower is better throughout, as with the bench's Brier
loss.
Resampling follows grade.bootstrap. Whole units (a Circa pair, a CEI scenario, a sarcasm writer)
are redrawn within the stratum their rows' groups name, and one set of redrawn units serves every
model, so each comparison stays paired row by row.
"""
import math
from collections import defaultdict
from itertools import combinations
from operator import neg
from random import Random
from statistics import NormalDist, fmean, stdev

import grade

DRAWS = 10000
SEED = 42
MINIMUM_MEANINGFUL_DIFFERENCE = (
    "Twice the measured instability, or the fixed bar if that is larger. The instability is the "
    "mean over models of each model's per-row noise, half the squared distance between its two "
    "answers to a row averaged over the rows, which is the loss one answer is expected to lose to "
    "its own wobble (methods audit M24). With the second answer in reversed order it covers "
    "run-to-run and order noise together.")


def strata(rows):
    """Each stratum's units, a stratum being the sorted groups of a unit's rows, as in
    grade.bootstrap."""
    units = grade.parts(rows, lambda r: r.unit)
    if len({len(block) for block in units.values()}) != 1:
        raise ValueError("Bootstrap requires equal-size units")
    result = defaultdict(list)
    for block in units.values():
        result[tuple(sorted({r.group for r in block}))].append(block)
    return result


def resample(rows, scores, draws=DRAWS, seed=SEED, inflate=False):
    """Each model's mean score on the rows and on each of `draws` redrawn sets of units.

    scores maps a model name to {row key: score}, and each model scores exactly these rows. With
    inflate, each stratum's redrawn mean moves away from its actual mean by sqrt(n/(n-1)) for its
    n units. That undoes the plain bootstrap's (n-1)/n shrinking of the variance, which matters
    when a stratum holds few units, such as ten Circa pairs per setting. With inflate off, a
    single model's draws are exactly grade.bootstrap's.
    """
    keys = {r.key for r in rows}
    if not rows or len(keys) != len(rows):
        raise ValueError("Expected rows with distinct keys")
    if not scores or any(set(s) != keys for s in scores.values()):
        raise ValueError("Every model must score exactly these rows")
    by_stratum = list(strata(rows).values())
    count = sum(map(len, by_stratum))
    factors = [math.sqrt(len(units) / (len(units) - 1)) if inflate and len(units) > 1 else 1.
               for units in by_stratum]
    means = {m: [[fmean(s[r.key] for r in unit) for unit in units] for units in by_stratum]
             for m, s in scores.items()}
    stratum_sums = {m: [sum(values) for values in stratum_means]
                    for m, stratum_means in means.items()}
    rng = Random(seed)
    result = {m: [] for m in scores}
    for _ in range(draws):
        picks = [rng.choices(range(len(units)), k=len(units)) for units in by_stratum]
        for m, stratum_means in means.items():
            total = 0
            for pick, values, actual, factor in zip(picks, stratum_means, stratum_sums[m], factors):
                drawn = sum(map(values.__getitem__, pick))
                total += drawn if factor == 1 else actual + factor * (drawn - actual)
            result[m].append(total / count)
    return dict(estimate={m: sum(s) / count for m, s in stratum_sums.items()}, draws=result)


def interval(values, level=.95):
    """Percentile interval, reading the same order statistics as grade.bootstrap does at 95%."""
    ordered = sorted(values)
    tail = (1 - level) / 2
    return [ordered[int(round(len(ordered) * tail, 9))],
            ordered[math.ceil(round(len(ordered) * (1 - tail), 9)) - 1]]


def p_value(values):
    """Two-sided bootstrap p-value for no gap. Twice the smaller share of draws on either side of
    zero, each share counted with one draw added so it is never zero."""
    below = sum(v <= 0 for v in values)
    above = sum(v >= 0 for v in values)
    return min(1., 2 * (min(below, above) + 1) / (len(values) + 1))


def difference(boot, a, b):
    """Model a's mean score minus model b's, on the rows and on every draw."""
    return (boot["estimate"][a] - boot["estimate"][b],
            [x - y for x, y in zip(boot["draws"][a], boot["draws"][b])])


def compare(boot, a, b, level=.95):
    """The paired gap between two models, or a model and a yardstick, with interval and p-value."""
    gap, values = difference(boot, a, b)
    return dict(a=a, b=b, estimate=gap, interval=interval(values, level), p=p_value(values))


def holm(family, pvalues, alpha=.05):
    """Holm's step-down correction over one named family, such as one test's comparisons.

    Each test of the bench is its own family, so the name says which. The chance of any false
    rejection within the family stays at most alpha.
    """
    if not pvalues or any(not 0 <= p <= 1 for p in pvalues.values()):
        raise ValueError("Expected at least one p-value between 0 and 1")
    adjusted, running = {}, 0.
    for i, name in enumerate(sorted(pvalues, key=pvalues.get)):
        running = max(running, min(1., (len(pvalues) - i) * pvalues[name]))
        adjusted[name] = running
    return dict(family=family, alpha=alpha,
                tests={name: dict(p=p, adjusted=adjusted[name], reject=adjusted[name] <= alpha)
                       for name, p in pvalues.items()})


def rank_sets(boot, level=.95):
    """Rank sets for every model at once from max-t tests of every pair of models.

    This is the simultaneous method of Mogstad, Romano, Shaikh and Wilhelm (2024). Rank 1 is the
    lowest mean score. For each ordered pair the hypothesis is that the first model is no better
    than the second, and each gap is divided by its bootstrap standard error. Romano and Wolf's
    step-down max-t test rejects hypotheses while keeping the chance of any false rejection at
    1 - level, using one set of redrawn units for every model. A model's set runs from one plus
    the number of models found better to the number of models minus those found worse, so all
    sets hold the true ranks together at least `level` of the time. A pair whose gap is the same
    in every draw is ordered by its sign without a test.

    `pairs` gives each gap's simultaneous interval from the first step's critical value. Rank sets
    can be narrower than those intervals suggest, since later steps test fewer hypotheses.
    """
    names = list(boot["estimate"])
    pairs, orderings = {}, set()
    for a, b in combinations(names, 2):
        gap, values = difference(boot, a, b)
        spread = stdev(values)
        pairs[a, b] = (gap, spread, [(v - gap) / spread for v in values] if spread else None)
        if not spread and gap:
            orderings.add((a, b) if gap < 0 else (b, a))
    # An ordering (x, y) says x was found to score lower than y. Each claim of that kind still
    # open keeps its observed t statistic.
    claims = {}
    for (a, b), (gap, spread, t) in pairs.items():
        if spread:
            claims[a, b], claims[b, a] = -gap / spread, gap / spread
    critical = None
    while claims:
        columns = []
        for (a, b), (gap, spread, t) in pairs.items():
            if (a, b) in claims and (b, a) in claims:
                columns.append(map(abs, t))
            elif (a, b) in claims:
                columns.append(map(neg, t))
            elif (b, a) in claims:
                columns.append(t)
        maxima = sorted(columns[0] if len(columns) == 1 else map(max, *columns))
        cutoff = maxima[math.ceil(round(level * len(maxima), 9)) - 1]
        critical = cutoff if critical is None else critical
        rejected = {claim for claim, stat in claims.items() if stat > cutoff}
        if not rejected:
            break
        orderings |= rejected
        for claim in rejected:
            del claims[claim]
    critical = critical or 0.
    return dict(
        level=level, critical=critical,
        pairs=[dict(a=a, b=b, estimate=gap,
                    interval=[gap - critical * spread, gap + critical * spread])
               for (a, b), (gap, spread, t) in pairs.items()],
        ranks={m: [1 + sum((x, m) in orderings for x in names),
                   len(names) - sum((m, x) in orderings for x in names)] for m in names})


def chance_best(boot):
    """Share of draws in which each model has the lowest mean score, ties shared equally.

    Descriptive only. Hall and Miller (2009) show a bootstrapped rank can be wrong when models are
    nearly tied, so this never supports a claim about which model is best (precedent P9).
    """
    names = list(boot["draws"])
    shares = dict.fromkeys(names, 0.)
    columns = [boot["draws"][m] for m in names]
    for draw in zip(*columns):
        lowest = min(draw)
        best = [m for m, x in zip(names, draw) if x == lowest]
        for m in best:
            shares[m] += 1 / len(best)
    return dict(descriptive=True, chance={m: s / len(columns[0]) for m, s in shares.items()})


def equivalence(values, margin, alpha=.05):
    """Two one-sided tests that a gap lies within plus or minus margin, from its bootstrap draws.

    Each side's p-value is the share of draws at or past that side's margin, with one draw added.
    The gap counts as equivalent when both sides reject at alpha, close to asking that its
    1 - 2 alpha percentile interval sits inside the margin.
    """
    if margin <= 0:
        raise ValueError("Expected a positive margin")
    low = (sum(v <= -margin for v in values) + 1) / (len(values) + 1)
    high = (sum(v >= margin for v in values) + 1) / (len(values) + 1)
    return dict(margin=margin, alpha=alpha, interval=interval(values, 1 - 2 * alpha),
                p=max(low, high), equivalent=max(low, high) < alpha)


def minimum_meaningful_difference(first, second, floor=0.):
    """The smallest gap between two models' mean scores on one test worth reporting.

    The definition is MINIMUM_MEANINGFUL_DIFFERENCE, from the precedent map's N9. first and
    second map each model to {row key: forecast}, a forecast being the probabilities a model put
    on each answer, from two askings of the same rows, such as the first and reversed answers on
    the 224-item subset with the reversal undone. A row where either answer is unusable (None) is
    left out. Per-row noise is in loss units, and since it measures how far each row's forecast
    moves rather than how far a mean over a few rows moves, its expected size is the same on the
    subset as on the main run. floor is the test's fixed bar.
    """
    if not first or set(first) != set(second):
        raise ValueError("Expected the same models in both askings")
    noise = {}
    for model, forecasts in first.items():
        if set(forecasts) != set(second[model]):
            raise ValueError("Expected the same rows in both askings")
        pairs = [(p, second[model][key]) for key, p in forecasts.items()
                 if p is not None and second[model][key] is not None]
        if not pairs or any(len(p) != len(q) for p, q in pairs):
            raise ValueError(f"Expected usable forecasts of one length for {model}")
        noise[model] = fmean(sum((x - y) ** 2 for x, y in zip(p, q)) / 2 for p, q in pairs)
    instability = fmean(noise.values())
    return dict(definition=MINIMUM_MEANINGFUL_DIFFERENCE, noise=noise, instability=instability,
                floor=floor, value=max(2 * instability, floor))


def _detection_thresholds(differences, units, alpha, family_size, sims, seed):
    """Per simulated comparison, the gaps it would find, above `up` or below `down`.

    Each comparison redraws `units` of the pilot's per-unit differences, centred on zero, and runs
    a normal-theory two-sided test at alpha / family_size. A planted gap shifts every redrawn
    difference without changing their spread, so each comparison's verdict depends on the gap
    only through these two thresholds.
    """
    if len(differences) < 2 or units < 2:
        raise ValueError("Expected at least two pilot differences and two units")
    centre = fmean(differences)
    centred = [d - centre for d in differences]
    critical = NormalDist().inv_cdf(1 - alpha / family_size / 2)
    rng = Random(seed)
    up, down = [], []
    for _ in range(sims):
        drawn = rng.choices(centred, k=units)
        mean, error = fmean(drawn), stdev(drawn) / math.sqrt(units)
        up.append(critical * error - mean)
        down.append(-critical * error - mean)
    return up, down


def power(differences, gap, units, alpha=.05, family_size=1, sims=DRAWS, seed=SEED):
    """Chance a paired comparison on `units` units finds a true gap of `gap` in the right direction.

    differences are per-unit paired gaps from a pilot, such as each Circa pair's loss gap between
    two models, or flips coded 1, -1 and 0 from two measured flip rates. They are shifted to mean
    `gap` and redrawn with replacement. Testing at alpha / family_size is Holm's first step in a
    family of family_size tests, so this is a floor on the power Holm gives. A gap of zero gives
    the false-positive rate in either direction. Strata are ignored.
    """
    up, down = _detection_thresholds(differences, units, alpha, family_size, sims, seed)
    if gap > 0:
        return sum(gap > u for u in up) / sims
    if gap < 0:
        return sum(gap < d for d in down) / sims
    return sum(u < 0 or d > 0 for u, d in zip(up, down)) / sims


def detectable_gap(differences, units, target=.8, alpha=.05, family_size=1, sims=DRAWS,
                   seed=SEED):
    """The positive gap past which power, with the same arguments, reaches `target`."""
    up, _ = _detection_thresholds(differences, units, alpha, family_size, sims, seed)
    return sorted(up)[math.ceil(round(target * sims, 9)) - 1]


def two_way_interval(values, first_cluster, second_cluster, level=.95):
    """Normal interval for the mean of `values` when rows cluster two ways, as sarcasm writers
    crossed with situations.

    values maps a row key to its paired gap, and each cluster map takes a row key to its writer or
    situation. The variance is Cameron, Gelbach and Miller's: first clusters plus second clusters
    minus single rows, each with the G/(G-1) small-sample factor for G clusters, as the methods
    audit computed for sarcasm (M21). When that comes out negative the larger one-way variance is
    used, as they suggest.
    """
    mean = fmean(values.values())

    def variance(cluster):
        sums = defaultdict(float)
        for key, value in values.items():
            sums[cluster(key)] += value - mean
        return len(sums) / (len(sums) - 1) * sum(s * s for s in sums.values()) / len(values) ** 2

    first, second = variance(first_cluster.__getitem__), variance(second_cluster.__getitem__)
    both = first + second - variance(lambda key: key)
    spread = math.sqrt(both if both >= 0 else max(first, second))
    z = NormalDist().inv_cdf(1 - (1 - level) / 2)
    return dict(estimate=mean, interval=[mean - z * spread, mean + z * spread])


def drop_one(rows, scores, part_of, level=.95, draws=DRAWS, seed=SEED, inflate=False):
    """Rank sets with each part left out in turn, such as each Circa setting or CEI subtype, and
    which models' ranges moved from the full set.

    part_of maps a row to its part. Leaving a part out drops every unit with a row in it, so
    units stay whole, and a sarcasm writer who replied in a dropped situation leaves with both
    replies. Dropping a reader changes the votes, so its scores are recomputed by the caller.
    """
    full = rank_sets(resample(rows, scores, draws, seed, inflate), level)["ranks"]
    dropped = {}
    for part in sorted({part_of(r) for r in rows}):
        gone = {r.unit for r in rows if part_of(r) == part}
        kept = [r for r in rows if r.unit not in gone]
        kept_scores = {m: {r.key: s[r.key] for r in kept} for m, s in scores.items()}
        ranks = rank_sets(resample(kept, kept_scores, draws, seed, inflate), level)["ranks"]
        dropped[part] = dict(ranks=ranks, moved=[m for m in ranks if ranks[m] != full[m]])
    return dict(ranks=full, dropped=dropped)
