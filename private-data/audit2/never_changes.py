"""Can a forecast that gives both rows of every pair the same answer pass the challenge criterion?
Uses only the reply-only word counter and held-out votes of other settings. Aggregates only."""
import os
import statistics as st

import grade
import references as refs
from study_cases import cases

TSV = os.environ["TSV"]
rows = cases("contrast", TSV)
half = refs.half_yes_no(rows)
wc = refs.word_counter(TSV, rows)["answer"]
# The counter reads only the reply, and both rows of a pair share the reply.
same = sum(wc[a.key] == wc[b.key] for a, b in grade.parts(rows, lambda r: r.unit).values())
print("pairs where the reply-only counter gives both rows the same forecast:", same, "of 100")

settings = sorted({r.views["full"]["context"] for r in rows})
for label, grid in (("blend toward half-half", [w / 50 for w in range(51)]),):
    forecast, weights = {}, []
    for s in settings:
        train = [r for r in rows if r.views["full"]["context"] != s]
        best = min(grid, key=lambda w: st.fmean(
            grade.loss([w * x + (1 - w) * y for x, y in zip(wc[r.key], half[r.key])], r.counts) for r in train))
        weights.append(best)
        for r in rows:
            if r.views["full"]["context"] == s:
                forecast[r.key] = [best * x + (1 - best) * y for x, y in zip(wc[r.key], half[r.key])]
    d = {r.key: grade.primary(r, forecast[r.key]) - grade.primary(r, half[r.key]) for r in rows}
    ci = grade.bootstrap(rows, d)
    by = {g: st.fmean(d[r.key] for r in rows if r.group == g) for g in ("shift", "stable")}
    print(f"{label}: weights {min(weights):.2f}..{max(weights):.2f}; minus half-half {st.fmean(d.values()):+.4f} "
          f"CI [{ci[0]:+.4f},{ci[1]:+.4f}] passes={ci[1] < 0}; shift {by['shift']:+.3f} stable {by['stable']:+.3f}")

# Oracle-free upper bound for a never-changes forecaster: the pair's pooled held-out vote share, leave-pair-out is
# impossible, so instead report what a never-changes forecaster would score if it matched the stable pairs perfectly
# and stayed at half-half on flip pairs (uses the scored votes, so it is a bound, not a yardstick).
bound = {}
for a, b in grade.parts(rows, lambda r: r.unit).values():
    if a.group == "stable":
        pooled = [(x + y) / (sum(a.counts) + sum(b.counts)) for x, y in zip(a.counts, b.counts)]
        bound[a.key] = bound[b.key] = pooled
    else:
        bound[a.key], bound[b.key] = half[a.key], half[b.key]
d = {r.key: grade.primary(r, bound[r.key]) - grade.primary(r, half[r.key]) for r in rows}
ci = grade.bootstrap(rows, d)
print(f"bound, never changes, perfect on stable pairs only: {st.fmean(d.values()):+.4f} CI [{ci[0]:+.4f},{ci[1]:+.4f}]")
