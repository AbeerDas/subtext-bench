import json,sys,random
from collections import Counter
from statistics import fmean,median,pstdev
R='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench'
sys.path.insert(0,R)
from pathlib import Path
from forecast_task import parse, prompt, plan
from study_cases import cases, stamp
import grade
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
rows=cases('cei',W/'cei')
byhash={}
for r in rows: byhash.setdefault(stamp(prompt('cei',r,'full')),[]).append(r)
print('scenarios',len(rows),'distinct full prompts',len(byhash),'max rows per prompt',max(len(v) for v in byhash.values()))
opus=[json.loads(l) for l in open(W/'round2/opus-cei.jsonl')]
think={r['hash'] for r in opus if r['output']>40}
plain={r['hash'] for r in opus if r['output']<=40}
print('think',len(think),'plain',len(plain))
def agree(hs):
    v=[max(c.counts) for h in hs for c in byhash[h]]
    return fmean(v),Counter(v)
print('reader top-vote size think',agree(think),'plain',agree(plain))
print('sum counts check',Counter(sum(c.counts) for c in rows))
def load(path):
    out={}
    for l in open(path):
        r=json.loads(l)
        if r.get('status')==200 and r['hash'] in byhash: out[r['hash']]=r
    return out
models={'opus':load(W/'round2/opus-cei.jsonl'),'astra':load(W/'round2/astra-cei.jsonl')}
for p in ['openai','anthropic','sail','ollama']:
    models[p]=load(W/'hosted'/f'{p}-cei-v2.jsonl')
def losses(rec,hs,valid_only=False):
    out=[]
    for h in hs:
        if h not in rec: continue
        p=parse(rec[h]['text'],8)
        if p is None and valid_only: continue
        p=[x/100 for x in p] if p else None
        for c in byhash[h]: out.append(grade.loss(p,c.counts))
    return out
uni=lambda hs:fmean(grade.loss([1/8]*8,c.counts) for h in hs for c in byhash[h])
print('uniform loss think %.3f plain %.3f'%(uni(think),uni(plain)))
for m,rec in models.items():
    a=losses(rec,think); b=losses(rec,plain); av=losses(rec,think,True); bv=losses(rec,plain,True)
    print('%-9s n=%d  think %.3f (n%d) plain %.3f (n%d) gap %+.3f | valid-only think %.3f (n%d) plain %.3f (n%d) gap %+.3f'%(m,len(rec),fmean(a),len(a),fmean(b),len(b),fmean(a)-fmean(b),fmean(av),len(av),fmean(bv),len(bv),fmean(av)-fmean(bv)))
# permutation p for opus gap (valid-only and invalid=2)
random.seed(0)
for vo in (False,True):
    allh=list(think|plain)
    rec=models['opus']
    L={h:fmean(losses(rec,[h],vo)) for h in allh if losses(rec,[h],vo)}
    hs=list(L); obs=fmean(L[h] for h in hs if h in think)-fmean(L[h] for h in hs if h in plain)
    k=sum(h in think for h in hs); cnt=0; N=20000
    for _ in range(N):
        random.shuffle(hs); d=fmean(L[h] for h in hs[:k])-fmean(L[h] for h in hs[k:])
        cnt+=d>=obs
    print('opus gap perm one-sided p (valid_only=%s): obs %+.3f p=%.3f'%(vo,obs,cnt/N))
