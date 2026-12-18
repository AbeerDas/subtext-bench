"""Aggregate-only: in pairs lost only to a tie, is the held-back majority among the tied top choices?"""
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
def tied(v): m=max(v); return tuple(i for i,x in enumerate(v) if x==m)
rows=cases('contrast',TSV); units=grade.parts(rows,lambda r:r.unit)
for prov in ['openai','sail']:
    txt={r['hash']:r['text'] for r in map(json.loads,open(W/'hosted'/f'{prov}-contrast-v2.jsonl')) if r['status']==200}
    f={r.key:parse(txt[stamp(prompt('contrast',r,'full'))],8) for r in rows}
    sets=Counter(); truth_in=Counter(); all_tie_sets=Counter(tied(v) for v in f.values() if v and len(tied(v))>1)
    for a,b in units.values():
        truth=[top(r.counts) if max(r.counts)>sum(r.counts)/2 else None for r in (a,b)]
        if set(truth)!={0,1}: continue
        p,q=f[a.key],f[b.key]
        tp=[top(p),top(q)]
        if tp!=truth and None in tp and all(x is None or x==t for x,t in zip(tp,truth)):
            for v,t in zip((p,q),truth):
                if top(v) is None:
                    sets[(tied(v),t)]+=1; truth_in[t in tied(v)]+=1
    print(prov,'tied sets on lost-to-tie sides (tied option indices, truth index):',dict(sets),'truth in tie:',dict(truth_in),'| all tied sets on 200 rows:',dict(all_tie_sets))
