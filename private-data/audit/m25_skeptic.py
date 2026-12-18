"""Aggregate-only recount of invalid answers across all saved v2 and round-2 run records."""
import json, re, sys, collections
from pathlib import Path
sys.path.insert(0,'/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench')
from forecast_task import parse
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
SIZE=dict(smoke=8,pairs=8,cei=8,csc=2,contrast=8)
files=sorted((W/'hosted').glob('*-v2.jsonl'))+sorted((W/'round2').glob('*-cei.jsonl'))
grand=collections.Counter()
for f in files:
    name=f.name
    task='cei' if f.parent.name=='round2' else name.split('-')[1]
    n=SIZE[task]
    rs=[json.loads(l) for l in f.open()]
    st=collections.Counter(r['status'] for r in rs)
    ok=[r for r in rs if r['status']==200]
    distinct=len({r['hash'] for r in ok})
    cats=collections.Counter(); totals=[]; fin=collections.Counter()
    for r in ok:
        t=r['text']
        if parse(t,n) is not None: continue
        fin[r.get('finish')]+=1
        s=(t or '').strip()
        fence='```' in s
        m=re.search(r'\[[^\[\]]*\]',s)
        if not m: cats['no_array'+('_fence' if fence else '')]+=1; continue
        try: a=json.loads(m.group(0))
        except Exception: cats['bad_array']+=1; continue
        exact = m.group(0)==s
        if not isinstance(a,list) or len(a)!=n: cats[f'len{len(a)}']+=1; continue
        if any(isinstance(x,float) for x in a): cats['float']+=1
        tot=sum(a); totals.append(tot)
        cats[('bare' if exact else 'extra_text')+('_fence' if fence else '')+('_sum100' if tot==100 else ('_zero' if tot==0 else '_sumoff'))]+=1
    print(f.parent.name+'/'+name,'status',dict(st),'ok',len(ok),'distinct',distinct,'invalid',sum(cats.values()),dict(cats),'totals',sorted(totals),'finish',dict(fin))
