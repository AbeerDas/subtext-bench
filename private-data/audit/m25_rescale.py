"""Aggregate-only: strict vs rescaled scores for every model, task and view that had invalid answers."""
import json, re, sys, os, statistics
from pathlib import Path
sys.path.insert(0,'/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench')
from forecast_task import parse, prompt
from study_cases import cases, stamp
import grade
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
SRC=dict(cei=W/'cei',pairs=os.path.expanduser('~/Downloads/circa-data.tsv'),contrast=os.path.expanduser('~/Downloads/circa-data.tsv'))
VIEWS=dict(cei=['answer','full'],pairs=['answer','qa','full'],contrast=['full'])
def bare_array(t,n):
    # only an exact bare array (no surrounding text), any nonneg numbers, positive sum
    try: a=json.loads(t.strip())
    except Exception: return None
    if isinstance(a,list) and len(a)==n and all(isinstance(x,(int,float)) and not isinstance(x,bool) and x>=0 for x in a) and sum(a)>0:
        return [x/sum(a) for x in a]
def any_array(t,n):
    m=re.search(r'\[[^\[\]]*\]',t)
    if not m: return None
    return bare_array(m.group(0),n)
def load(m,task):
    f=W/'round2'/f'{m}-cei.jsonl' if m in ('astra','opus') else W/'hosted'/f'{m}-{task}-v2.jsonl'
    return {r['hash']:r['text'] for r in map(json.loads,open(f)) if r['status']==200}
out={}
for task in ['cei','pairs','contrast']:
    rows=cases(task,SRC[task]); n=len(rows[0].options)
    for m in ['openai','anthropic','sail','ollama']+(['astra','opus'] if task=='cei' else []):
        txt=load(m,task)
        for v in (VIEWS[task] if m not in ('astra','opus') else ['full']):
            strict=[];bare=[];anyy=[];valid=[];rescued_loss=[];inv=0
            for r in rows:
                t=txt[stamp(prompt(task,r,v))]
                s=parse(t,n)
                if s:
                    L=grade.loss([x/100 for x in s],r.counts); strict.append(L); bare.append(L); anyy.append(L); valid.append(L)
                else:
                    inv+=1; strict.append(2.)
                    q=bare_array(t,n); bare.append(grade.loss(q,r.counts) if q else 2.)
                    q2=any_array(t,n); anyy.append(grade.loss(q2,r.counts) if q2 else 2.)
                    if q2: rescued_loss.append(grade.loss(q2,r.counts))
            out[(task,m,v)]=dict(strict=statistics.fmean(strict),bare=statistics.fmean(bare),any=statistics.fmean(anyy),valid=statistics.fmean(valid),inv=inv)
            if inv:
                print(task,m,v,'rows',len(rows),'invalid',inv,'strict',round(statistics.fmean(strict),4),'rescale_bare_only',round(statistics.fmean(bare),4),'rescale_incl_extra_text',round(statistics.fmean(anyy),4),'valid_only',round(statistics.fmean(valid),4),'rescued_losses',[round(x,3) for x in sorted(rescued_loss)])
print('CEI full, all six:')
for m in ['openai','anthropic','sail','ollama','astra','opus']:
    d=out[('cei',m,'full')]; print(' ',m,{k:round(v,4) if isinstance(v,float) else v for k,v in d.items()})
print('Ranks per task and view, strict vs rescaled (incl extra text):')
for (task,views,ms) in [('cei',['answer','full'],['openai','anthropic','sail','ollama']),('pairs',['answer','qa','full'],['openai','anthropic','sail','ollama']),('contrast',['full'],['openai','anthropic','sail','ollama'])]:
    for v in views:
        s=sorted(ms,key=lambda m:out[(task,m,v)]['strict']); r=sorted(ms,key=lambda m:out[(task,m,v)]['any'])
        print(' ',task,v,'strict',[(m,round(out[(task,m,v)]['strict'],4)) for m in s],'rescaled',[(m,round(out[(task,m,v)]['any'],4)) for m in r],'SAME' if s==r else 'CHANGED')
