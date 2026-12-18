"""Aggregates only. The human leave-one-reader-out reference at different blend weights toward the even split,
and blended toward the usual mix instead."""
import sys, statistics as st
sys.path.insert(0, sys.argv[1])
import grade, references as refs
from study_cases import cases
def loo(rows, w, base):
    out = []
    for r in rows:
        k, n = len(r.counts), sum(r.counts)
        row = []
        for i, c in enumerate(r.counts):
            if not c: continue
            p = [w * (cc - (j == i)) / (n - 1) + (1 - w) * base[r.key][j] for j, cc in enumerate(r.counts)]
            row += [grade.loss(p, [int(j == i) for j in range(k)])] * c
        out.append(st.fmean(row))
    return st.fmean(out)
for task, path in (("cei", sys.argv[2]), ("csc", sys.argv[3]), ("pairs", sys.argv[4]), ("contrast", sys.argv[4])):
    rows = cases(task, path)
    even = refs.even_split(rows); mix = refs.held_out_mix(rows)
    line = [f"{task:8s}"]
    for w in (1.0, .9, .5):
        line.append(f"w{w}: even {loo(rows, w, even):.3f} mix {loo(rows, w, mix):.3f}")
    print(" | ".join(line))
