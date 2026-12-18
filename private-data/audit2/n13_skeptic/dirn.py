import runpy, sys
from collections import Counter
sys.argv = ["x"]
# reuse definitions without the bootstrap loops
src = open("rq1.py").read().split('for label, truth, mf in')[0]
g = {}
exec(compile(src, "rq1_head", "exec"), g)
side, norm, units, cm_ref, truth_side = g["side"], g["norm"], g["units"], g["cm_ref"], g["truth_side"]
for name, f in cm_ref.items():
    c = Counter()
    for u in units:
        if truth_side[u[0].unit] != "flip":
            continue
        rs = [side(norm(r.counts)) for r in u]
        ms = [side(f[r.key]) if f[r.key] is not None else None for r in u]
        if None in ms or ms[0] == ms[1]:
            c["no flip"] += 1
        elif ms == rs:
            c["right way"] += 1
        else:
            c["wrong way"] += 1
    print(f"{name:11s} on 48 reader flips {dict(c)}")
