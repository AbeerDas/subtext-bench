"""Aggregate-only: are the items where Opus thought harder for other systems and for readers?"""
import json,sys
from pathlib import Path
from statistics import fmean, median
R='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench'
sys.path.insert(0,R)
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
from forecast_task import parse, prompt
from study_cases import cases, stamp
import grade
rows=cases('cei',W/'cei')
byhash={}
for r in rows: byhash.setdefault(stamp(prompt('cei',r,'full')),[]).append(r)
opus={r['hash']:r for r in map(json.loads,open(W/'round2/opus-cei.jsonl'))}
think={h for h,r in opus.items() if r['output']>40}
plain={h for h in opus if h not in think}
def loadrun(path):
    out={}
    for r in map(json.loads,open(path)):
        if r['status']!=200: continue
        p=parse(r['text'],8); out[r['hash']]=[x/100 for x in p] if p else None
    return out
runs={'astra':W/'round2/astra-cei.jsonl','mini':W/'hosted/openai-cei-v2.jsonl','haiku':W/'hosted/anthropic-cei-v2.jsonl','deepseek':W/'hosted/sail-cei-v2.jsonl','gemma':W/'hosted/ollama-cei-v2.jsonl'}
for name,path in runs.items():
    d=loadrun(path)
    def L(hs): return fmean(grade.loss(d.get(h),c.counts) for h in hs for c in byhash[h] if h in d)
    print(f'{name:8s} loss on Opus-thinking items {L(think):.3f}  other items {L(plain):.3f}')
def agree(hs):
    xs=[max(c.counts)/sum(c.counts) for h in hs for c in byhash[h]]
    return fmean(xs), sum(x==1 for x in xs)/len(xs)
print('reader top-vote share, unanimous share: thinking %.3f %.3f | other %.3f %.3f'%(*agree(think),*agree(plain)))
el=sorted(r['elapsed'] for r in opus.values()); print('opus elapsed p99 %.2f max %.2f'%(el[int(.99*len(el))],el[-1]))
import collections
# correlation of opus output tokens with mean other-model loss
