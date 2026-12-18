import json
from pathlib import Path
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
for p in ['anthropic','openai']:
    recs=[json.loads(l) for l in (W/'hosted'/f'{p}-cei-v2.jsonl').open()]
    ok=[r for r in recs if r['status']==200]
    s=sum(r['usd'] for r in ok); n=len(ok)
    print(p,'cei n',n,'total usd %.4f'%s,'per prompt %.6f'%(s/n),'x300 %.4f'%(300*s/n))
for m in ['astra','opus']:
    recs=[json.loads(l) for l in (W/'round2'/f'{m}-cei.jsonl').open()]
    ok=[r for r in recs if r['status']==200]
    print(m,'n',len(ok),'usd %.4f'%sum(r['usd'] for r in ok))
