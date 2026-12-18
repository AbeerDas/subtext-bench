"""Aggregate-only recheck of M27: tie rules on the reversal challenge, and order vs repeat top changes."""
import json, os, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0,'/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench')
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
from study_cases import cases, stamp
from forecast_task import parse, prompt
import grade
TSV=os.path.expanduser('~/Downloads/circa-data.tsv')
def top(v): m=max(v); return v.index(m) if v.count(m)==1 else None
def tied(v): m=max(v); return [i for i,x in enumerate(v) if x==m]
def credit(v,t):
    s=tied(v); return (1/len(s)) if t in s else 0.
rows=cases('contrast',TSV); units=grade.parts(rows,lambda r:r.unit)
ctrl=cases('pairs',TSV)[:20:2]
for prov in ['openai','anthropic','sail','ollama']:
    txt={r['hash']:r['text'] for r in map(json.loads,open(W/'hosted'/f'{prov}-contrast-v2.jsonl')) if r['status']==200}
    f={r.key:parse(txt[stamp(prompt('contrast',r,'full'))],8) for r in rows}
    tie_sizes=Counter(len(tied(v)) for v in f.values() if v and len(tied(v))>1)
    tie_vals=Counter(max(v) for v in f.values() if v and len(tied(v))>1)
    out={}
    for kind in ('flip','stable'):
        strict=split=generous=0; tie_pairs=0; truth_in_tie=0
        for a,b in units.values():
            truth=[top(r.counts) if max(r.counts)>sum(r.counts)/2 else None for r in (a,b)]
            if kind=='flip' and set(truth)!={0,1}: continue
            if kind=='stable' and not (truth[0] is not None and truth[0]==truth[1]): continue
            p,q=f[a.key],f[b.key]
            if p is None or q is None: continue
            strict+= [top(p),top(q)]==truth
            c=[credit(p,truth[0]),credit(q,truth[1])]
            split+= c[0]*c[1]
            generous+= all(x>0 for x in c)
            if len(tied(p))>1 or len(tied(q))>1: tie_pairs+=1
        out[kind]=(strict,round(split,2),generous,tie_pairs)
    # order vs repeat on 10 pairs controls
    recs={(r['group'],r['i']):r for r in map(json.loads,open(W/'hosted'/f'{prov}-diagnostics.jsonl'))}
    orig={r['hash']:r['text'] for r in map(json.loads,open(W/'hosted'/f'{prov}-pairs-v2.jsonl')) if r['status']==200}
    n=0; rv_strict=rp_strict=rv_any=rp_any=0; rv_tie=rp_tie=0
    for i,row in enumerate(ctrl):
        o=parse(orig[stamp(prompt('pairs',row,'full'))],8); rv=parse(recs[('reverse',i)]['text'],8); rp=parse(recs[('repeat',i)]['text'],8)
        if not(o and rv and rp): continue
        n+=1; rv=rv[::-1]
        both_untied=lambda x,y: top(x) is not None and top(y) is not None
        rv_strict+= both_untied(o,rv) and top(o)!=top(rv)
        rp_strict+= both_untied(o,rp) and top(o)!=top(rp)
        rv_any+= top(o)!=top(rv); rp_any+= top(o)!=top(rp)
        rv_tie+= top(rv) is None; rp_tie+= top(rp) is None
    print(prov,'flip strict/split/generous/pairs-with-tie',out['flip'],'| stable',out['stable'],
          '| tie sizes',dict(tie_sizes),'tie max values',dict(tie_vals),
          '| order n',n,'reverse untied-change',rv_strict,'repeat untied-change',rp_strict,
          'reverse any-change',rv_any,'repeat any-change',rp_any,'tied tops rev/rep',rv_tie,rp_tie)
