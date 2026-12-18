"""Averaged-minus-separate diagnostic by group and held-back unanimity band. Aggregates only."""
from statistics import fmean
import load, grade
rows, out = load.load("contrast")
units = grade.parts(rows, lambda r: r.unit)
for p, ps in out.items():
    f = ps["full"]; res = {}
    for u in units.values():
        a, b = u
        if f[a.key] is None or f[b.key] is None: continue
        m = [(x + y) / 2 for x, y in zip(f[a.key], f[b.key])]
        d = fmean([grade.loss(m, a.counts), grade.loss(m, b.counts)]) - fmean([grade.loss(f[a.key], a.counts), grade.loss(f[b.key], b.counts)])
        band = "both-unanimous" if max(a.counts) == 3 and max(b.counts) == 3 else "not-both"
        res.setdefault((a.group, band), []).append(d)
        res.setdefault((a.group, "all"), []).append(d)
    print(load.NAME[p], " ".join(f"{g}/{bd} n={len(v)} {fmean(v):+.3f}" for (g, bd), v in sorted(res.items())))
