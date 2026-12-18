import re
from collections import Counter
from pathlib import Path
from statistics import fmean
import circa_task as ct, circa_pairs as cp, contrast as co
from public_circa import iter_circa, CUES
TSV=str(Path('~/Downloads/circa-data.tsv').expanduser())
with open(TSV,encoding='utf-8-sig',newline='') as s:
    recs=list(iter_circa(s))
rows=[r for r,_ in recs]; panels=[v for _,v in recs]
idx=[i for i,r in enumerate(rows) if CUES['i guess'].search(r['answer-Y'])]
print('rows',len(idx))
c=Counter(v for i in idx for v in panels[i]); n=sum(c.values())
print('votes',n,{k:(v,round(v/n,3)) for k,v in c.most_common()})
O=ct.ORDER
def vec(d): return [d.get(l,0) for l in O]
pooled=[round(100*c.get(l,0)/n) for l in O]; pooled[0]+=100-sum(pooled)
cands={
 'owner reading 80 Yes / 20 Probably yes':vec({'Yes':80,'Probably yes / sometimes yes':20}),
 'owner reading 100 Yes':vec({'Yes':100}),
 '50 Yes / 50 Probably yes':vec({'Yes':50,'Probably yes / sometimes yes':50}),
 'hedge reading 20 Yes / 80 Probably yes':vec({'Yes':20,'Probably yes / sometimes yes':80}),
 'pooled crowd mix (in-sample)':pooled,
}
for name,v in cands.items():
    L=[ct.loss(v,tuple(panels[i].count(l) for l in O)) for i in idx]
    print(f'{name}: mean Brier {fmean(L):.3f}')
# question form
req=re.compile(r"^\s*(would|could|can|will|are you (willing|able|going|free|up for)|do you (want|mind|need)|would you mind|wanna)\b",re.I)
print('questions in request or willingness form:',sum(bool(req.search(rows[i]['question-X'])) for i in idx),'of',len(idx))
print('answers where "i guess so" appears:',sum(bool(re.search(r"\bi\s+guess\s+so\b",rows[i]['answer-Y'],re.I)) for i in idx))
# contrast pool and screen
pool=cp.pool(rows); inpool={i for v in pool.values() for i in v}
print('in same-reply pool:',sum(i in inpool for i in idx))
print('pass two-vote Yes/No screen:',sum(co.screen(rows[i]['id'].strip(),panels[i]) is not None for i in idx))
