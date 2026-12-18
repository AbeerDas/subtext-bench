"""M28 skeptic: how much does rounding to a 5-point grid move the Brier score? Aggregates only."""
import load, grade
from statistics import fmean
def round5(p):
    # p sums to 1; round to multiples of .05 with largest remainder so it sums to 1
    raw=[x*20 for x in p]; fl=[int(x) for x in raw]
    short=20-sum(fl)
    order=sorted(range(len(p)),key=lambda i:raw[i]-fl[i],reverse=True)
    for i in order[:short]: fl[i]+=1
    return [x/20 for x in fl]
def round10(p):
    raw=[x*10 for x in p]; fl=[int(x) for x in raw]
    short=10-sum(fl)
    order=sorted(range(len(p)),key=lambda i:raw[i]-fl[i],reverse=True)
    for i in order[:short]: fl[i]+=1
    return [x/10 for x in fl]
for task in ['cei','csc','pairs']:
    rows,out=load.load(task)
    for p,ps in out.items():
        f=ps['full']
        valid=[r for r in rows if f[r.key]]
        a=fmean(grade.loss(f[r.key],r.counts) for r in valid)
        b=fmean(grade.loss(round5(f[r.key]),r.counts) for r in valid)
        c=fmean(grade.loss(round10(f[r.key]),r.counts) for r in valid)
        mx=fmean(max(f[r.key]) for r in valid)
        print(f'{task:6s} {load.NAME[p]:20s} n {len(valid)} loss {a:.4f} round5 {b:.4f} (d {b-a:+.4f}) round10 {c:.4f} (d {c-a:+.4f}) mean_max {mx:.3f}')
