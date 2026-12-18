"""Aggregate-only: score invalid sum-error arrays after renormalizing, by model, task and view."""
import json, re, sys, os, statistics
from pathlib import Path
REPO='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench'
sys.path.insert(0,REPO)
from forecast_task import parse, prompt
from study_cases import cases, stamp
import grade
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
SRC=dict(cei=W/'cei',pairs=os.path.expanduser('~/Downloads/circa-data.tsv'),csc=os.path.expanduser('~/Downloads/data_part2.csv'),contrast=os.path.expanduser('~/Downloads/circa-data.tsv'))
VIEWS=dict(cei=['answer','full'],pairs=['answer','qa','full'],csc=['answer','full'],contrast=['full'])
def lenient(t,n):
    s=t.strip()
    m=re.fullmatch(r'\s*(?:```(?:json)?\s*)?(\[[^\[\]]*\])\s*(?:```)?\s*',s) or re.search(r'\[[^\[\]]*\]',s)
    if not m: return None
    try: a=json.loads(m.group(1) if m.re.groups else m.group(0))
    except Exception: return None
    if not (isinstance(a,list) and len(a)==n and all(isinstance(x,(int,float)) and not isinstance(x,bool) and x>=0 for x in a) and sum(a)>0): return None
    return [x/sum(a) for x in a]
def load(m,task):
    f=W/'round2'/f'{m}-cei.jsonl' if m in ('astra','opus') else W/'hosted'/f'{m}-{task}-v2.jsonl'
    return {r['hash']:r['text'] for r in map(json.loads,open(f)) if r['status']==200}
for task in ['cei','pairs','contrast']:
    rows=cases(task,SRC[task]); n=len(rows[0].options)
    for m in ['openai','anthropic','sail','ollama']+(['astra','opus'] if task=='cei' else []):
        txt=load(m,task)
        for v in (VIEWS[task] if m not in ('astra','opus') else ['full']):
            strict=[];len_=[];inv=0;rescued=0;maxp=[]
            for r in rows:
                t=txt[stamp(prompt(task,r,v))]
                s=parse(t,n)
                if s: p=[x/100 for x in s]; strict.append(grade.loss(p,r.counts)); len_.append(strict[-1]); maxp.append(max(p))
                else:
                    inv+=1; strict.append(2.)
                    q=lenient(t,n)
                    if q: rescued+=1; len_.append(grade.loss(q,r.counts))
                    else: len_.append(2.)
            if inv or v=='answer':
                print(task,m,v,'rows',len(rows),'invalid_rows',inv,'rescued',rescued,'strict',round(statistics.fmean(strict),4),'renormalized',round(statistics.fmean(len_),4),'mean_max_valid',round(statistics.fmean(maxp),3))
