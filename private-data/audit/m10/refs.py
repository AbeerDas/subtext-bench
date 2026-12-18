"""M10 skeptic: per-task human references, noise floor, fitted blends, paired gaps. Aggregates only."""
import os, sys
from pathlib import Path
from statistics import fmean
REPO = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench"
W = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work")
sys.path.insert(0, REPO)
import grade, external
import study_cases as sc
from forecast_task import plan

SRC = {"pairs": os.path.expanduser("~/Downloads/circa-data.tsv"),
       "contrast": os.path.expanduser("~/Downloads/circa-data.tsv"),
       "csc": os.path.expanduser("~/Downloads/data_part2.csv"),
       "cei": str(W / "cei")}
PROV = ("openai", "anthropic", "sail", "ollama")

def votes_of(r):
    return [i for i, c in enumerate(r.counts) for _ in range(c)]

def loo(rows, w, base):
    per_row = {}
    for r in rows:
        v = votes_of(r); k = len(r.counts); out = []
        for j in range(len(v)):
            o = v[:j] + v[j+1:]
            q = [w * o.count(i) / len(o) + (1 - w) * base[r.key][i] for i in range(k)]
            out.append(sum((q[i] - (i == v[j])) ** 2 for i in range(k)))
        per_row[r.key] = fmean(out)
    return per_row

def floor(r):
    n = sum(r.counts)
    return 1 - sum(c * (c - 1) for c in r.counts) / (n * (n - 1))

def mixes(rows):
    tot = [sum(c) for c in zip(*(r.counts for r in rows))]
    out = {}
    for block in grade.parts(rows, lambda r: r.unit).values():
        m = [a - sum(r.counts[i] for r in block) for i, a in enumerate(tot)]
        for r in block:
            out[r.key] = [x / sum(m) for x in m]
    return out

for t in ("pairs", "contrast", "csc", "cei"):
    rows = sc.cases(t, SRC[t])
    k = len(rows[0].options); n = {sum(r.counts) for r in rows}
    uni = {r.key: [1 / k] * k for r in rows}; mix = mixes(rows)
    raw = loo(rows, 1, uni)
    fl = fmean(floor(r) for r in rows)
    print(f"== {t}: rows {len(rows)} votes/row {n} k={k}")
    print(f"   LOO raw {fmean(raw.values()):.4f}  n/(n-1)*floor {fmean(floor(r) * sum(r.counts) / (sum(r.counts) - 1) for r in rows):.4f}  unbiased noise floor {fl:.4f}")
    for nm, base in (("even", uni), ("usual mix", mix)):
        best = min((fmean(loo(rows, w / 20, base).values()), w / 20) for w in range(21))
        print(f"   half toward {nm}: {fmean(loo(rows, .5, base).values()):.4f}   best in-sample w={best[1]:.2f} -> {best[0]:.4f}")
    if t == "cei":
        continue
    views = rows[0].views
    jobs = plan(t, rows, list(views))
    for p in PROV:
        rawr = external.import_responses(W / "normalized" / f"{p}-{t}.jsonl", jobs)
        full = grade.explicit(t, rows, rawr, list(views))["full"]
        m = fmean(grade.primary(r, full[r.key]) for r in rows)
        d = {r.key: grade.primary(r, full[r.key]) - raw[r.key] for r in rows}
        half = loo(rows, .5, uni if t == "csc" else mix)
        d2 = {r.key: grade.primary(r, full[r.key]) - half[r.key] for r in rows}
        lo, hi = grade.bootstrap(rows, d); lo2, hi2 = grade.bootstrap(rows, d2)
        print(f"   {p:9s} full {m:.3f}  minus raw panel {fmean(d.values()):+.3f} [{lo:+.3f},{hi:+.3f}]  minus half panel {fmean(d2.values()):+.3f} [{lo2:+.3f},{hi2:+.3f}]  minus floor {m - fl:+.3f}")
