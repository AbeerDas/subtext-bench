import json,statistics as st
from pathlib import Path
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
for f in ['round2/astra-cei.jsonl','round2/opus-cei.jsonl']:
    r=[json.loads(l) for l in (W/f).open()]
    usd=sum(x['usd'] for x in r); n=len(r)
    print(f,'n',n,'usd %.4f per call %.5f'%(usd,usd/n),'mean in %.0f mean out %.1f'%(st.mean(x['input'] for x in r),st.mean(x['output'] for x in r)))
# mean input tokens per task from hosted haiku and openai (to scale cost to other tasks)
for prov in ['anthropic','openai']:
    for t in ['pairs','cei','csc','contrast','smoke']:
        p=W/'hosted'/f'{prov}-{t}-v2.jsonl'
        r=[json.loads(l) for l in p.open()]; ok=[x for x in r if x['status']==200]
        print(prov,t,'n',len(r),'mean input %.0f'%st.mean(x['input'] for x in ok))
