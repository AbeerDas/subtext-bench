import sys
from statistics import fmean
sys.argv = ["x"]
exec(open("refs.py").read().split("for t in (")[0])
for t in ("pairs", "contrast"):
    rows = sc.cases(t, SRC[t]); k = 8
    uni = {r.key: [1 / k] * k for r in rows}
    half = loo(rows, .5, uni)
    jobs = plan(t, rows, list(rows[0].views))
    for p in PROV:
        full = grade.explicit(t, rows, external.import_responses(W / "normalized" / f"{p}-{t}.jsonl", jobs), list(rows[0].views))["full"]
        d = {r.key: grade.primary(r, full[r.key]) - half[r.key] for r in rows}
        lo, hi = grade.bootstrap(rows, d)
        print(f"{t} {p:9s} minus half-even panel {fmean(d.values()):+.3f} [{lo:+.3f},{hi:+.3f}]")
