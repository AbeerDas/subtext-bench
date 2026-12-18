import load
from statistics import fmean
from collections import Counter
rows,out=load.load('csc')
def auc(pos,neg):
    s=0
    for a in pos:
        for b in neg: s+= 1 if a>b else .5 if a==b else 0
    return s/(len(pos)*len(neg))
for p,ps in out.items():
    for v in ('answer','full'):
        f=ps[v]
        # vote-level AUC: each observer vote is a label, forecast is P(yes)
        pos=[f[r.key][0] for r in rows for _ in range(r.counts[0])]
        neg=[f[r.key][0] for r in rows for _ in range(r.counts[1])]
        hi=[f[r.key][0] for r in rows if r.counts[0]>=3]; lo=[f[r.key][0] for r in rows if r.counts[0]<=1]
        vals=Counter(round(f[r.key][0]*100) for r in rows)
        print(f'{load.NAME[p]:20s} {v:6s} vote AUC {auc(pos,neg):.3f} | majority AUC {auc(hi,lo):.3f} | mean P(yes) {fmean(f[r.key][0] for r in rows):.2f} | top yes-values {vals.most_common(4)}')
print('reader yes share',sum(r.counts[0] for r in rows)/1024)
