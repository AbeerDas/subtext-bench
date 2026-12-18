"""Within-subtype shuffle control for three-reader, eight-emotion CEI forecasts.

Positive shuffle_gain means correct scenario assignment reduces Brier loss relative
to random reassignment within subtype. All permutations include possible fixed
points. Invalid forecasts stay in place and cost 2 in both penalized means.
A positive gain alone does not establish calibration or rule out lexical cues.
"""
from collections import defaultdict
from math import isclose, isfinite
from statistics import fmean


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def _center(xs):
    return tuple(fmean(column) for column in zip(*xs, strict=True))


def signal(rows, ps):
    """Use one row per scenario. ps maps every key to probabilities or None.

    For a group, E[p_permuted dot q] = mean(p) dot mean(q). The squared
    forecast norms sum to the same value after every shuffle. This gives an
    exact expected loss, without simulation. Only valid cases participate.
    Reader agreement samples two different members of the same panel. Model
    concentration is the repeat probability for two independent draws from p.
    A comparison of those quantities assumes comparable readers and sampling.
    """
    rows = list(rows)
    keys = {row.key for row in rows}
    if not rows or len(keys) != len(rows) or set(ps) != keys:
        raise ValueError("Expected nonempty unique rows with exact forecast coverage")
    labels = tuple(rows[0].options)
    if len(labels) != 8 or len(set(labels)) != 8:
        raise ValueError("Expected eight distinct emotion labels")
    groups = defaultdict(list)
    losses, norms, agreements = [], [], []
    peaks, observed = [], []
    for row in rows:
        counts = row.counts
        if (tuple(row.options) != labels or len(counts) != 8
                or any(type(n) is not int or n < 0 for n in counts) or sum(counts) != 3):
            raise ValueError("Expected a consistent label order and three CEI votes")
        p = ps[row.key]
        if p is None:
            continue
        if (not isinstance(p, (list, tuple)) or len(p) != 8
                or any(type(x) not in (int, float) or not 0 <= x <= 1 or not isfinite(x) for x in p)
                or not isclose(sum(p), 1.0, rel_tol=0, abs_tol=1e-6)):
            raise ValueError("Expected eight probabilities or None")
        q = tuple(n / 3 for n in counts)
        groups[row.group].append((p, q))
        norms.append(_dot(p, p))
        losses.append(1 + norms[-1] - 2 * _dot(p, q))
        agreements.append(sum(n * (n - 1) for n in counts) / 6)
        peaks.append(max(p))
        observed.append(fmean(y for x, y in zip(p, q) if x == peaks[-1]))

    n, valid = len(rows), len(losses)
    bad = n - valid
    sums = {k: (None, None) for k in labels}
    actual = shuffled = gain = None
    if valid:
        # Each subtype contributes in proportion to its number of valid rows.
        shuffled_match = 0.
        for block in groups.values():
            predictions, votes = zip(*block)
            shuffled_match += len(block) * _dot(_center(predictions), _center(votes))
        actual = fmean(losses)
        shuffled = 1 + fmean(norms) - 2 * shuffled_match / valid
        gain = shuffled - actual
        pp, qq = zip(*(pair for block in groups.values() for pair in block))
        sums = dict(zip(labels, zip(_center(pp), _center(qq))))

    return {
        "n": n, "valid": valid, "invalid": bad,
        "valid_by_subtype": {k: len(groups[k]) for k in sorted({r.group for r in rows})},
        "valid_loss": actual, "expected_shuffled_loss": shuffled, "shuffle_gain": gain,
        "penalized_loss": (sum(losses) + 2 * bad) / n,
        "penalized_shuffled_loss": ((shuffled or 0.) * valid + 2 * bad) / n,
        "penalized_shuffle_gain": gain * valid / n if valid else None,
        "forecast_concentration": fmean(norms) if valid else None,
        "reader_agreement": fmean(agreements) if valid else None,
        "top_forecast": fmean(peaks) if valid else None,
        "top_observed": fmean(observed) if valid else None,
        "by_emotion": {k: {"forecast": x, "observed": y} for k, (x, y) in sums.items()},
    }
