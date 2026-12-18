"""Aggregate-only. Pilot repeat and reversed controls on 10 Circa items: noise term V = half squared distance."""
import json, os, sys
from statistics import fmean, median
from pathlib import Path
REPO='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench'
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
sys.path.insert(0,REPO)
from study_cases import cases, stamp
from forecast_task import parse, prompt
TSV=os.path.expanduser('~/Downloads/circa-data.tsv')
rows=cases('pairs',TSV)[:20:2]
allrep=[];allrev=[]
for prov in ['openai','anthropic','sail','ollama']:
    recs={(r['group'],r['i']):r for r in map(json.loads,open(W/'hosted'/f'{prov}-diagnostics.jsonl'))}
    orig={r['hash']:r['text'] for r in map(json.loads,open(W/'hosted'/f'{prov}-pairs-v2.jsonl')) if r['status']==200}
    Vrep=[];Vrev=[]
    for i,row in enumerate(rows):
        o=parse(orig[stamp(prompt('pairs',row,'full'))],8)
        rp=parse(recs[('repeat',i)]['text'],8); rv=parse(recs[('reverse',i)]['text'],8)
        if o and rp:
            Vrep.append(sum((a/100-b/100)**2 for a,b in zip(o,rp))/2)
        if o and rv:
            rv=list(reversed(rv))
            Vrev.append(sum((a/100-b/100)**2 for a,b in zip(o,rv))/2)
    allrep.append(fmean(Vrep)); allrev.append(fmean(Vrev))
    print(prov,'n_rep',len(Vrep),'V_repeat',round(fmean(Vrep),4),'n_rev',len(Vrev),'V_order',round(fmean(Vrev),4))
print('median V_repeat',round(median(allrep),4),'x2',round(2*median(allrep),4),'max x2',round(2*max(allrep),4))
print('median V_order',round(median(allrev),4),'x2',round(2*median(allrev),4),'min x2',round(2*min(allrev),4))
