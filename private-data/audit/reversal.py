"""Aggregate-only analysis of the pilot repeat and reversed-order controls."""
import json, hashlib, os, sys
from statistics import fmean
from pathlib import Path
REPO='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench'
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
sys.path.insert(0,REPO)
from diagnostics import controls
from study_cases import cases
from forecast_task import parse, prompt
import grade
TSV=os.path.expanduser('~/Downloads/circa-data.tsv')
rows=cases('pairs',TSV)[:20:2]
jobs=[j for j in controls(TSV) if j[0] in ('repeat','reverse')]
def sq(p,q): return sum((a-b)**2 for a,b in zip(p,q))
def tv(p,q): return sum(abs(a-b) for a,b in zip(p,q))/2
for prov in ['openai','anthropic','sail','ollama']:
    recs={(r['group'],r['i']):r for r in map(json.loads,open(W/'hosted'/f'{prov}-diagnostics.jsonl'))}
    orig={}
    for line in open(W/'hosted'/f'{prov}-pairs-v2.jsonl'):
        r=json.loads(line)
        if r['status']==200: orig[r['hash']]=r['text']
    out=dict(n=0,L_orig=[],L_rep=[],L_rev=[],L_avg_or=[],tv_rep=[],tv_rev=[],tv_rev_raw=[],first_shift=[],last_shift=[],ignored=0,sqgap_or=[],sqgap_rep=[])
    for i,row in enumerate(rows):
        o=parse(orig[hashlib.sha256(json.dumps(prompt('pairs',row,'full'),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()],8)
        rep=parse(recs[('repeat',i)]['text'],8)
        revraw=parse(recs[('reverse',i)]['text'],8)
        if not (o and rep and revraw): continue
        o=[x/100 for x in o]; rep=[x/100 for x in rep]; revraw=[x/100 for x in revraw]
        rev=list(reversed(revraw))  # undo
        out['n']+=1
        out['L_orig'].append(grade.loss(o,row.counts)); out['L_rep'].append(grade.loss(rep,row.counts)); out['L_rev'].append(grade.loss(rev,row.counts))
        avg=[(a+b)/2 for a,b in zip(o,rev)]
        out['L_avg_or'].append(grade.loss(avg,row.counts))
        out['tv_rep'].append(tv(o,rep)); out['tv_rev'].append(tv(o,rev)); out['tv_rev_raw'].append(tv(o,revraw))
        # mass on canonical label 'yes' (index 0) when first vs when last; 'other' (index 7)
        out['first_shift'].append(o[0]-rev[0])   # yes listed first (orig) minus yes listed last (rev)
        out['last_shift'].append(rev[7]-o[7])    # other listed first (rev) minus other listed last (orig)
        out['ignored']+= tv(o,revraw)<tv(o,rev)
        out['sqgap_or'].append(sq(o,rev)/4)   # Jensen gap of averaging two orders: mean sq dev from mean = ||a-b||^2/4
        out['sqgap_rep'].append(sq(o,rep)/4)
    s={k:(round(fmean(v),4) if isinstance(v,list) and v else v) for k,v in out.items()}
    print(prov,json.dumps(s))
