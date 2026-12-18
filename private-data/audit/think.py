import json,sys
from pathlib import Path
from statistics import fmean, median
from collections import Counter
R='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench'
sys.path.insert(0,R)
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
from forecast_task import parse, prompt
from study_cases import cases, stamp
import grade
rows=cases('cei',W/'cei')
byhash={}
for r in rows: byhash.setdefault(stamp(prompt('cei',r,'full')),[]).append(r)
recs=[json.loads(l) for l in open(W/'round2/opus-cei.jsonl')]
think=[r for r in recs if r['output']>40]; plain=[r for r in recs if r['output']<=40]
print('opus output tokens: plain median',median(r['output'] for r in plain),'max',max(r['output'] for r in plain),
      '| thinking n',len(think),'median',median(r['output'] for r in think),'min',min(r['output'] for r in think))
print('total output tokens',sum(r['output'] for r in recs),'share in thinking items %.2f'%(sum(r['output'] for r in think)/sum(r['output'] for r in recs)))
def L(rs):
    out=[]
    for r in rs:
        p=parse(r['text'],8); p=[x/100 for x in p] if p else None
        for c in byhash[r['hash']]: out.append(grade.loss(p,c.counts))
    return fmean(out),len(out)
print('loss (invalid=2) thinking items %.3f n=%d ; plain items %.3f n=%d'%(*L(think),*L(plain)))
print('subtypes of thinking items',dict(Counter(byhash[r['hash']][0].group for r in think)))
# elapsed
print('elapsed median thinking %.2f plain %.2f'%(median(r['elapsed'] for r in think),median(r['elapsed'] for r in plain)))
