import load, grade, re
from collections import Counter
rows,out=load.load('contrast')
units=grade.parts(rows,lambda r:r.unit)
NEG=re.compile(r"\b(not|never|no|don't|doesn't|didn't|isn't|aren't|wasn't|won't|haven't|hasn't|can't|dislike|hate|avoid)\b|n't",re.I)
def top(xs):
    m=max(xs); return xs.index(m) if xs.count(m)==1 else None
c=Counter()
for u in units.values():
    a,b=u
    truth=[top(r.counts) if max(r.counts)>sum(r.counts)/2 else None for r in u]
    kind='flip' if set(truth)=={0,1} else 'stable' if truth[0] is not None and truth[0]==truth[1] else 'other'
    na,nb=bool(NEG.search(a.views['full']['X'])),bool(NEG.search(b.views['full']['X']))
    c[kind,'asym' if na!=nb else 'sym']+=1
print(dict(c))
