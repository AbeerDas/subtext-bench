"""M28 skeptic: the existing letter log-probability arm (GPT-2, round3/local). Aggregates only."""
import load, grade
from pathlib import Path
from statistics import fmean
import study_cases as sc
for task in ['cei','csc','pairs','contrast']:
    rows=sc.cases(task,load.SRC[task])
    est,diag=grade.restricted(rows,load.W/'round3'/'local'/f'gpt2-{task}.jsonl')
    f=est['full']
    l=fmean(grade.loss(f[r.key],r.counts) for r in rows)
    n=len(rows[0].options); u=fmean(grade.loss([1/n]*n,r.counts) for r in rows)
    mx=fmean(max(f[r.key]) for r in rows)
    print(f'{task:8s} GPT-2 letters full loss {l:.4f} uniform {u:.4f} mean_max {mx:.3f} order_tv {diag["order_tv"]:.3f} letter_mass {diag["letter_mass"]:.3f}')
