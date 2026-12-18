import json,sys,statistics as st
from collections import Counter
from pathlib import Path
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
def q(xs,p):
    xs=sorted(xs); return xs[min(len(xs)-1,int(p*len(xs)))] if xs else None
for f in sorted(list((W/'hosted').glob('*-v2.jsonl'))+list((W/'round2').glob('*.jsonl'))):
    recs=[json.loads(l) for l in f.open()]
    ok=[r for r in recs if r['status']==200]
    keys=sorted({k for r in recs for k in r})
    print(f.parent.name+'/'+f.name, 'n',len(recs),'ok',len(ok),'status',dict(Counter(r['status'] for r in recs)))
    print('  fields',keys)
    print('  requested',dict(Counter(r.get('model') for r in recs)),'resolved',dict(Counter(r.get('resolved') for r in ok)))
    print('  finish',dict(Counter(r.get('finish') for r in ok)))
    outs=[r['output'] for r in ok]; el=[r['elapsed'] for r in recs]
    print('  out tokens median',st.median(outs) if outs else None,'p99',q(outs,.99),'max',max(outs) if outs else None,
          ' elapsed median %.2f p99 %.2f max %.2f'%(st.median(el),q(el,.99),max(el)))
    st_=[r['started'] for r in recs]
    import datetime
    print('  window UTC',datetime.datetime.utcfromtimestamp(min(st_)).isoformat(timespec='minutes'),'to',datetime.datetime.utcfromtimestamp(max(st_)).isoformat(timespec='minutes'))
