"""What would a forecaster that knew each scenario's true reader mix show on 3-vote panels?
Dirichlet population model matched to CEI's observed agreement rates. Aggregates only."""
import math, sys
from collections import Counter
from pathlib import Path
from random import Random
from statistics import fmean
REPO = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
sys.path.insert(0, str(REPO))
import study_cases as sc
rows = sc.cases("cei", REPO.parent.parent / "work/cei")
tot = Counter()
for r in rows:
    for i, c in enumerate(r.counts): tot[i] += c
base = [tot[i] / sum(tot.values()) for i in range(8)]
obs = Counter(max(r.counts) for r in rows)
print("observed unanimous/two-one/three-way", obs[3], obs[2], obs[1])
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
rng = Random(1)
def draw(alpha):
    g = [rng.gammavariate(alpha*b, 1) for b in base]; s = sum(g); return [x/s for x in g]
for alpha in (0.5, 1, 2, 3, 5):
    sims = []
    for _ in range(20000):
        p = draw(alpha)
        votes = Counter(rng.choices(range(8), weights=p, k=3))
        sims.append((p, max(votes.values()), votes))
    rate = Counter(m for _, m, _ in sims)
    n = len(sims)
    top = {m: fmean(max(p) for p, mm, _ in sims if mm == m) for m in (1, 2, 3)}
    rho = spearman([ent(p) for p, _, _ in sims[:5000]], [ent([v[i]/3 for i in range(8)]) for _, _, v in sims[:5000]])
    hit = fmean(v[max(range(8), key=lambda i: p[i])] == 3 for p, m, v in sims if m == 3)
    print(f"alpha={alpha}: unanimous {rate[3]/n:.3f} two-one {rate[2]/n:.3f} three-way {rate[1]/n:.3f} | "
          f"true top prob unan {top[3]:.3f} two-one {top[2]:.3f} three-way {top[1]:.3f} | spearman {rho:+.2f} | "
          f"true favorite = unanimous label {hit:.2f}")
