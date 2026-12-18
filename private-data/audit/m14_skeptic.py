"""Skeptic check of M14. Aggregates only."""
import os
from collections import Counter
from statistics import fmean

import load, grade
import circa_task as ct, contrast as cx, public_circa as pc
from public_circa import iter_circa

TSV = os.path.expanduser("~/Downloads/circa-data.tsv")
ORDER = list(ct.ORDER)
HEDGE = {"Probably yes / sometimes yes", "Probably no", "Conditional yes", "In the middle", "Unsure"}
HI = [i for i, l in enumerate(ORDER) if l in HEDGE]
YN = [ORDER.index("Yes"), ORDER.index("No")]

with open(TSV, encoding="utf-8-sig", newline="") as f:
    rows, panels = zip(*iter_circa(f))
ids = [r["id"].strip() for r in rows]

# 1. Yes+No vote shares
allv = Counter(v for p in panels for v in p)
print(f"Release Yes+No share {(allv['Yes']+allv['No'])/sum(allv.values()):.1%}, labels seen {sorted(allv)}")
for task in ("pairs", "contrast"):
    rs = load.sc.cases(task, TSV)
    tot = [sum(r.counts[i] for r in rs) for i in range(8)]
    n = sum(tot)
    print(f"{task}: Yes+No scored share {(tot[0]+tot[1])/n:.1%} hedge {sum(tot[i] for i in HI)/n:.1%} other {tot[7]/n:.1%}")

# 2. Unanimity comparisons on like-for-like vote counts
five = [i for i, p in enumerate(panels) if len(p) == 5]
held = lambda i: [panels[i][k] for k in cx.vote_order(ids[i])[2:]]
u3_all = fmean(len(set(held(i))) == 1 for i in five)
print(f"Release: five-vote unanimity {fmean(len(set(panels[i]))==1 for i in five):.1%}; "
      f"unanimity of the same three held-back positions {u3_all:.1%}")
scr_clear = [i for i in five if cx.screen(ids[i], panels[i]) is not None]
hc = Counter(v for i in scr_clear for v in held(i))
print(f"Release rows whose two screening votes agree on Yes or No: {len(scr_clear)} "
      f"({len(scr_clear)/len(five):.1%}); their held-back hedge share {sum(hc[h] for h in HEDGE)/sum(hc.values()):.1%}, "
      f"held-back three-vote unanimity {fmean(len(set(held(i)))==1 for i in scr_clear):.1%}")
crs = load.sc.cases("contrast", TSV)
u3 = lambda rs: fmean(max(r.counts) == 3 for r in rs)
print(f"Challenge all 100 shift rows held-back unanimity {u3([r for r in crs if r.group=='shift']):.1%}, "
      f"all 100 control rows {u3([r for r in crs if r.group=='stable']):.1%}")
prs = load.sc.cases("pairs", TSV)
print(f"Primary pairs five-vote unanimity {fmean(max(r.counts)==5 for r in prs):.1%}")

# 3. Model hedge mass and loss pieces
def relax_idx():
    rel = [pc.RELAXED.get(l, l) for l in ORDER]; cl = sorted(set(rel)); return cl, [cl.index(x) for x in rel]
CL, IDX = relax_idx()
def col(v):
    o = [0] * len(CL)
    for i, x in enumerate(v): o[IDX[i]] += x
    return o
for task, view in (("pairs", "full"), ("pairs", "qa"), ("contrast", "full")):
    rs, out = load.load(task)
    for p, ps in out.items():
        f = ps[view]
        valid = [r for r in rs if f[r.key] is not None]
        hm = fmean(sum(f[r.key][i] for i in HI) for r in valid)
        # loss carried in hedge cells: sum over hedge cells of mean squared error vs one-hot votes
        def cells(r, idx):
            q = [c / sum(r.counts) for c in r.counts]
            pr = f[r.key]
            return sum(pr[i] ** 2 - 2 * pr[i] * q[i] + q[i] for i in idx)
        tot = fmean(grade.loss(f[r.key], r.counts) for r in valid)
        hcell = fmean(cells(r, HI) for r in valid)
        strict_all = fmean(grade.loss(f[r.key], r.counts) for r in rs)
        relax_all = fmean(grade.loss(col(f[r.key]), col(r.counts)) if f[r.key] is not None else 2.0 for r in rs)
        print(f"{task:8s} {view:4s} {load.NAME[p]:20s} valid {len(valid)} hedge mass {hm:.1%} "
              f"loss in hedge cells {hcell:.3f} of {tot:.3f} ({hcell/tot:.0%}) | invalid-as-2 strict {strict_all:.3f} relaxed {relax_all:.3f}")
