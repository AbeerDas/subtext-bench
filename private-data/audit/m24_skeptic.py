"""Aggregate-only checks for M24: halving identity, softened-scale noise, bootstrap of noise."""
import json, os, sys
from random import Random
from statistics import fmean
from pathlib import Path
REPO='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench'
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
sys.path.insert(0,REPO)
from study_cases import cases, stamp
from forecast_task import parse, prompt
import grade
TSV=os.path.expanduser('~/Downloads/circa-data.tsv')
rows=cases('pairs',TSV)[:20:2]
run=json.load(open(REPO+'/results/runs/2026-12-17-strong-emotion.json'))
w=list(run['softening']['kept_share_of_lean'].values())
print('kept share of lean min/mean/max', round(min(w),3), round(fmean(w),3), round(max(w),3))
soft=[v['softened_one_weight'] for v in run['comparison'].values()]
print('softened spread', round(max(soft)-min(soft),4))
raw=sorted((v['all_rows'],k) for k,v in run['comparison'].items())
print('raw all_rows sorted', [(k,round(x,4)) for x,k in raw])
print('adjacent raw gaps', [round(raw[i+1][0]-raw[i][0],4) for i in range(len(raw)-1)])
for prov in ['openai','anthropic','sail','ollama']:
    recs={(r['group'],r['i']):r for r in map(json.loads,open(W/'hosted'/f'{prov}-diagnostics.jsonl'))}
    orig={r['hash']:r['text'] for r in map(json.loads,open(W/'hosted'/f'{prov}-pairs-v2.jsonl')) if r['status']==200}
    V=[];Lmean=[];Lavg=[];Lraw=[]
    for i,row in enumerate(rows):
        o=parse(orig[stamp(prompt('pairs',row,'full'))],8); rp=parse(recs[('repeat',i)]['text'],8)
        if not(o and rp): continue
        o=[x/100 for x in o]; rp=[x/100 for x in rp]
        v=sum((a-b)**2 for a,b in zip(o,rp))/2
        V.append(v); Lraw.append(grade.loss(o,row.counts))
        Lmean.append((grade.loss(o,row.counts)+grade.loss(rp,row.counts))/2)
        Lavg.append(grade.loss([(a+b)/2 for a,b in zip(o,rp)],row.counts))
    gap=fmean(Lmean)-fmean(Lavg)
    rng=Random(0); boots=sorted(fmean(rng.choice(V) for _ in V) for _ in range(5000))
    print(prov,'n',len(V),'V',round(fmean(V),4),'boot90',(round(boots[250],4),round(boots[4750],4)),
          'meanloss-loss(avg2)',round(gap,4),'=V/2',round(fmean(V)/2,4),
          'meanloss-V',round(fmean(Lmean)-fmean(V),4),'loss(avg2)',round(fmean(Lavg),4),
          'V*w^2(mean w)',round(fmean(V)*fmean(w)**2,5))
