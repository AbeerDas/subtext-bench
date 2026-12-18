"""M02 skeptic check. Aggregates only."""
import json, math, sys
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from statistics import fmean
REPO = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
WORK = REPO.parent.parent / "work"
sys.path.insert(0, str(REPO))
import external, grade, study_cases as sc
CEI = WORK / "cei"
rows = sc.cases("cei", CEI)
E = sc.EMOTIONS
fc = {}
ej, _ = external.build_plan("cei", CEI)
for p in ("openai", "anthropic", "sail", "ollama"):
    raw = external.import_responses(WORK / "normalized" / f"{p}-cei.jsonl", ej)
    fc[p] = grade.explicit("cei", rows, raw, ["full"])["full"]
for name in ("astra", "opus"):
    log = [json.loads(l) for l in (WORK / "round2" / f"{name}-cei.jsonl").open()]
    raw = {r["hash"]: r["text"] for r in log if r["status"] == 200}
    fc[name] = grade.explicit("cei", rows, raw, ["full"])["full"]
un = [r for r in rows if max(r.counts) == 3]
two = [r for r in rows if max(r.counts) == 2]
print("n rows", len(rows), "unanimous", len(un), "two-one", len(two))
tot = Counter()
for r in rows:
    for i, c in enumerate(r.counts): tot[i] += c
base = [tot[i]/sum(tot.values()) for i in range(8)]
print("overall vote shares", {E[i]: round(base[i], 3) for i in range(8)})
const = max(range(8), key=base.__getitem__)
print("constant", E[const], "unanimous hit", sum(r.counts[const] == 3 for r in un), "/", len(un),
      "two-one majority hit", sum(r.counts[const] == 2 for r in two), "/", len(two))

def exact_ci(k, n):
    # Clopper-Pearson via beta quantile bisection
    from math import comb
    def cdf(x, k, n): return sum(comb(n, i) * x**i * (1-x)**(n-i) for i in range(k+1))
    def bis(f):
        lo, hi = 0.0, 1.0
        for _ in range(60):
            m = (lo+hi)/2
            if f(m): hi = m
            else: lo = m
        return (lo+hi)/2
    lo = 0.0 if k == 0 else bis(lambda x: 1 - cdf(x, k-1, n) >= 0.025)
    hi = 1.0 if k == n else bis(lambda x: cdf(x, k, n) <= 0.025)
    return lo, hi

print("\n== unanimous rows: invalid / tied top / unique top, hits, tie-split hits, mean prob on the agreed label ==")
for m, f in fc.items():
    inv = sum(f[r.key] is None for r in un)
    tied = sum(f[r.key] is not None and grade.top(f[r.key]) is None for r in un)
    uniq = [r for r in un if f[r.key] is not None and grade.top(f[r.key]) is not None]
    hits = sum(r.counts[grade.top(f[r.key])] == 3 for r in uniq)
    split = 0.0
    for r in un:
        p = f[r.key]
        if p is None: continue
        mx = max(p); tops = [i for i, x in enumerate(p) if x == mx]
        split += (r.counts.index(3) in tops) / len(tops)
    pm = fmean(f[r.key][r.counts.index(3)] for r in un if f[r.key] is not None)
    lo, hi = exact_ci(hits, len(uniq))
    print(f"{m:9s} invalid {inv} tied {tied} unique {len(uniq)} hits {hits} = {hits/len(uniq):.2f} [{lo:.2f},{hi:.2f}] "
          f"| over all 43, tie-split {split/len(un):.2f} | mean prob on agreed label {pm:.3f}")
print(f"base-rate prior mean prob on agreed label {fmean(base[r.counts.index(3)] for r in un):.3f}; uniform .125")

print("\n== two-one rows: favourite = majority label ==")
for m, f in fc.items():
    uniq = [r for r in two if f[r.key] is not None and grade.top(f[r.key]) is not None]
    hits = sum(r.counts[grade.top(f[r.key])] == 2 for r in uniq)
    print(f"{m:9s} {hits}/{len(uniq)} = {hits/len(uniq):.2f}")

def ent(p): return -sum(x*math.log(x) for x in p if x > 0)
def spearman(a, b):
    def rank(v):
        o = sorted(range(len(v)), key=v.__getitem__); r=[0.0]*len(v); i=0
        while i < len(v):
            j=i
            while j+1 < len(v) and v[o[j+1]] == v[o[i]]: j+=1
            for k in range(i, j+1): r[o[k]] = (i+j)/2
            i=j+1
        return r
    ra, rb = rank(a), rank(b); ma, mb = fmean(ra), fmean(rb)
    return sum((x-ma)*(y-mb) for x,y in zip(ra,rb))/math.sqrt(sum((x-ma)**2 for x in ra)*sum((y-mb)**2 for y in rb))

print("\n== confidence gap (top prob unanimous minus three-way), bootstrap within kind; spearman entropy ==")
rng = Random(7)
for m, f in fc.items():
    U = [max(f[r.key]) for r in un if f[r.key] is not None]
    T = [max(f[r.key]) for r in rows if max(r.counts) == 1 and f[r.key] is not None]
    g = fmean(U) - fmean(T)
    bs = sorted(fmean(rng.choices(U, k=len(U))) - fmean(rng.choices(T, k=len(T))) for _ in range(4000))
    valid = [r for r in rows if f[r.key] is not None]
    rho = spearman([ent(f[r.key]) for r in valid], [ent([c/3 for c in r.counts]) for r in valid])
    print(f"{m:9s} gap {g:+.3f} [{bs[100]:+.3f},{bs[3899]:+.3f}] spearman {rho:+.2f} (n={len(valid)})")
