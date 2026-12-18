"""Aggregate-only: tied top choices on the challenge, and top-choice changes under reversal vs repeat."""
import json, os, sys
from pathlib import Path
sys.path.insert(0,'/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench')
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
from study_cases import cases, stamp
from forecast_task import parse, prompt
import grade
TSV=os.path.expanduser('~/Downloads/circa-data.tsv')
def top(v): m=max(v); return v.index(m) if v.count(m)==1 else None
rows=cases('contrast',TSV); units=grade.parts(rows,lambda r:r.unit)
ctrl=cases('pairs',TSV)[:20:2]
for prov in ['openai','anthropic','sail','ollama']:
    txt={r['hash']:r['text'] for r in map(json.loads,open(W/'hosted'/f'{prov}-contrast-v2.jsonl')) if r['status']==200}
    f={r.key:parse(txt[stamp(prompt('contrast',r,'full'))],8) for r in rows}
    ties=sum(1 for v in f.values() if v and top(v) is None); flips=both=tie_miss=0
    for a,b in units.values():
        truth=[top(r.counts) if max(r.counts)>sum(r.counts)/2 else None for r in (a,b)]
        if set(truth)!={0,1}: continue
        flips+=1; p,q=f[a.key],f[b.key]
        if p is None or q is None: continue
        tp=[top(p),top(q)]
        if tp==truth: both+=1
        elif None in tp and all(x is None or x==t for x,t in zip(tp,truth)): tie_miss+=1
    recs={(r['group'],r['i']):r for r in map(json.loads,open(W/'hosted'/f'{prov}-diagnostics.jsonl'))}
    orig={r['hash']:r['text'] for r in map(json.loads,open(W/'hosted'/f'{prov}-pairs-v2.jsonl')) if r['status']==200}
    n=rev_ch=rep_ch=0
    for i,row in enumerate(ctrl):
        o=parse(orig[stamp(prompt('pairs',row,'full'))],8); rv=parse(recs[('reverse',i)]['text'],8); rp=parse(recs[('repeat',i)]['text'],8)
        if not(o and rv and rp): continue
        n+=1; rv=rv[::-1]
        rev_ch+= top(o) is not None and top(rv) is not None and top(o)!=top(rv)
        rep_ch+= top(o)!=top(rp)
    print(prov,'challenge tied tops',ties,'/200 flips',flips,'both right',both,'lost only to a tie',tie_miss,'| untied top changed reversed',rev_ch,'repeat',rep_ch,'of',n)
