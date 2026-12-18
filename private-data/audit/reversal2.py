import json, hashlib, os, sys
from statistics import fmean
from pathlib import Path
sys.path.insert(0,'/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench')
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
from study_cases import cases, stamp
from forecast_task import parse, prompt
import grade
TSV=os.path.expanduser('~/Downloads/circa-data.tsv')
rows=cases('pairs',TSV)[:20:2]
print('human share on these 10',[round(sum(r.counts[j] for r in rows)/sum(sum(r.counts) for r in rows),3) for j in range(8)])
for prov in ['openai','anthropic','sail','ollama']:
    recs={(r['group'],r['i']):r for r in map(json.loads,open(W/'hosted'/f'{prov}-diagnostics.jsonl'))}
    orig={r['hash']:r['text'] for r in map(json.loads,open(W/'hosted'/f'{prov}-pairs-v2.jsonl')) if r['status']==200}
    d=[];top_change=0;n=0;top_rev_match=0
    for i,row in enumerate(rows):
        o=parse(orig[stamp(prompt('pairs',row,'full'))],8); rv=parse(recs[('reverse',i)]['text'],8)
        if not(o and rv): continue
        rv=rv[::-1]; n+=1
        d.append([b-a for a,b in zip(o,rv)])
        to=o.index(max(o)); tr=rv.index(max(rv)); top_change+= to!=tr
    print(prov,'n',n,'top choice changed',top_change,'mean mass change by canonical label (reversed minus original)',[round(fmean(x[j] for x in d),1) for j in range(8)])
