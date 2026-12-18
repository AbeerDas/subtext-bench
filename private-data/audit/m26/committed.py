"""Aggregate-only: Gemma context gain on rows where its reply-only answer committed vs abstained."""
import json, re, sys, os, statistics
from pathlib import Path
sys.path.insert(0,'/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench')
from forecast_task import parse, prompt
from study_cases import cases, stamp
import grade
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
rows=cases('pairs',os.path.expanduser('~/Downloads/circa-data.tsv'))
T={m:{x['hash']:x['text'] for x in map(json.loads,open(W/'hosted'/f'{m}-pairs-v2.jsonl')) if x['status']==200} for m in ['openai','anthropic','sail','ollama']}
def L(m,r,v):
    s=parse(T[m][stamp(prompt('pairs',r,v))],8); return None if s is None else grade.loss([x/100 for x in s],r.counts)
committed=[];abst=[]
for r in rows:
    s=parse(T['ollama'][stamp(prompt('pairs',r,'answer'))],8)
    (committed if (s and s[6]<50) else abst).append(r)
print('gemma committed rows',len(committed),'abstained rows (allzero+prose+unsure>=50)',len(abst))
for m in T:
    for name,sub in [('committed',committed),('abstained',abst)]:
        a=[L(m,r,'answer') for r in sub]; f=[L(m,r,'full') for r in sub]
        pr=[(x,y) for x,y in zip(a,f) if x is not None and y is not None]
        print(m,name,'valid pairs',len(pr),'reply',round(statistics.fmean(p[0] for p in pr),4),'full',round(statistics.fmean(p[1] for p in pr),4),'gain',round(statistics.fmean(p[1]-p[0] for p in pr),4))
# Gemma if every abstention (allzero, prose, unsure>=50) scored as even split
ev=[]
for r in rows:
    s=parse(T['ollama'][stamp(prompt('pairs',r,'answer'))],8)
    ev.append(grade.loss([x/100 for x in s],r.counts) if (s and s[6]<50) else grade.loss([1/8]*8,r.counts))
f=[L('ollama',r,'full') for r in rows]
print('gemma reply abstentions-as-even',round(statistics.fmean(ev),4),'gain',round(statistics.fmean(f)-statistics.fmean(ev),4))
