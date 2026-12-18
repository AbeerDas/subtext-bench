"""M02: sensitivity of the perfect-knowledge yardstick to the population model. Aggregates only."""
import math, sys
from collections import Counter
from pathlib import Path
from random import Random
from statistics import fmean
REPO = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
sys.path.insert(0, str(REPO))
import study_cases as sc
rows = sc.cases("cei", REPO.parent.parent / "work/cei")
E = sc.EMOTIONS
tot = Counter()
for r in rows:
    for i, c in enumerate(r.counts): tot[i] += c
base = [tot[i] / sum(tot.values()) for i in range(8)]
print("unanimous label x subtype:", sorted(Counter((r.group[:8], E[r.counts.index(3)]) for r in rows if max(r.counts) == 3).items()))
print("observed profile", {k: round(v/300, 3) for k, v in sorted(Counter(max(r.counts) for r in rows).items())})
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
def summarise(name, sims):
    n = len(sims); rate = Counter(m for _, m, _ in sims)
    top = {m: fmean(max(p) for p, mm, _ in sims if mm == m) for m in (1, 3)}
    rho = spearman([ent(p) for p, _, _ in sims[:6000]], [ent([v[i]/3 for i in range(8)]) for _, _, v in sims[:6000]])
    hit = fmean(v[max(range(8), key=lambda i: p[i])] == 3 for p, m, v in sims if m == 3)
    print(f"{name}: profile u {rate[3]/n:.3f} 2-1 {rate[2]/n:.3f} 3w {rate[1]/n:.3f} | gap {top[3]-top[1]:.3f} | rho {rho:+.2f} | fav=unan {hit:.2f}")
for seed in (1, 2):
    rng = Random(seed)
    for alpha in (3.5, 4, 4.5):
        sims = []
        for _ in range(30000):
            g = [rng.gammavariate(alpha*b, 1) for b in base]; s = sum(g); p = [x/s for x in g]
            v = Counter(rng.choices(range(8), weights=p, k=3)); sims.append((p, max(v.values()), v))
        summarise(f"dirichlet seed{seed} alpha {alpha}", sims)
# Mixture: a share of scenarios are clear (one label at weight w), the rest sit at base rate
rng = Random(3)
for share, w in ((0.3, 0.6), (0.2, 0.75), (0.5, 0.4)):
    sims = []
    for _ in range(30000):
        if rng.random() < share:
            k = rng.choices(range(8), weights=base)[0]; p = [(1-w)*b + (w if i == k else 0) for i, b in enumerate(base)]
        else:
            p = base[:]
        v = Counter(rng.choices(range(8), weights=p, k=3)); sims.append((p, max(v.values()), v))
    summarise(f"mixture clear share {share} weight {w}", sims)
