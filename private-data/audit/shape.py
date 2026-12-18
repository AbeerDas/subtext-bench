"""Aggregate-only forecast shape statistics per model and task (full view)."""
import json, sys, statistics, collections
from pathlib import Path
REPO='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench'
sys.path.insert(0,REPO)
from forecast_task import parse, plan, prompt
from study_cases import cases, stamp
import grade
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
import os
SRC=dict(cei=W/'cei',pairs=os.path.expanduser('~/Downloads/circa-data.tsv'),csc=os.path.expanduser('~/Downloads/data_part2.csv'),contrast=os.path.expanduser('~/Downloads/circa-data.tsv'))
def load(model,task):
    if model in ('astra','opus'):
        f=W/'round2'/f'{model}-cei.jsonl'
    else:
        f=W/'hosted'/f'{model}-{task}-v2.jsonl'
    return {r['hash']:r for r in map(json.loads,open(f)) if r['status']==200}
for task in ['cei','pairs','csc']:
    rows=cases(task,SRC[task]); n=len(rows[0].options)
    human=[sum(r.counts[j] for r in rows)/sum(sum(r.counts) for r in rows) for j in range(n)]
    print('==',task,'human vote share by position',[round(x,3) for x in human])
    models=['openai','anthropic','sail','ollama']+(['astra','opus'] if task=='cei' else [])
    for m in models:
        recs=load(m,task)
        fs=[]
        for r in rows:
            t=recs[stamp(prompt(task,r,'full'))]['text']
            v=parse(t,n)
            if v: fs.append((r,v))
        vecs=[tuple(v) for _,v in fs]
        c=collections.Counter(vecs)
        mult5=sum(all(x%5==0 for x in v) for v in vecs)/len(vecs)
        mult10=sum(all(x%10==0 for x in v) for v in vecs)/len(vecs)
        zeros=statistics.fmean(sum(x==0 for x in v) for v in vecs)
        pos=[statistics.fmean(v[j] for v in vecs)/100 for j in range(n)]
        topfirst=sum(v.index(max(v))==0 and v.count(max(v))==1 for v in vecs)/len(vecs)
        toplast=sum(v.index(max(v))==n-1 and v.count(max(v))==1 for v in vecs)/len(vecs)
        maxp=statistics.fmean(max(v) for v in vecs)/100
        print(f' {m:9s} valid {len(vecs)} distinct {len(c)} modal_share {c.most_common(1)[0][1]/len(vecs):.3f} top5vec_share {sum(k for _,k in c.most_common(5))/len(vecs):.3f} all_mult5 {mult5:.3f} all_mult10 {mult10:.3f} zeros/forecast {zeros:.2f} mean_max {maxp:.3f} top_first {topfirst:.3f} top_last {toplast:.3f}')
        print('    mass by position',[round(x,3) for x in pos])
