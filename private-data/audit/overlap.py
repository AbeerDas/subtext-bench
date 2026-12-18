import json,sys
from pathlib import Path
sys.path.insert(0,'/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench')
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
from forecast_task import parse
h=lambda f:{json.loads(l)['hash'] for l in open(f) if json.loads(l)['status']==200}
pil=h(W/'hosted/anthropic-cei-v2.jsonl'); r2=h(W/'round2/opus-cei.jsonl'); r2a=h(W/'round2/astra-cei.jsonl')
print('pilot cei hashes',len(pil),'opus',len(r2),'astra',len(r2a),'opus subset of pilot',r2<=pil,'overlap',len(r2&pil),'astra==opus',r2==r2a)
# check hosted hash == input_sha? 
recs=[json.loads(l) for l in open(W/'hosted/anthropic-cei-v2.jsonl')]
print('hosted hash equals input_sha (sha256 of raw prompt):',sum(r['hash']==r['input_sha'] for r in recs),'of',len(recs))
# Opus long outputs vs invalid
for m in ('opus','astra'):
    rs=[json.loads(l) for l in open(W/f'round2/{m}-cei.jsonl')]
    inv=[r for r in rs if parse(r['text'],8) is None]
    longo=[r for r in rs if r['output']>40]
    print(m,'invalid',len(inv),'long(>40 out tok)',len(longo),'invalid among long',sum(parse(r['text'],8) is None for r in longo),
          'out tokens of invalid',sorted(r['output'] for r in inv),'text len of long (chars) median',sorted(len(r['text']) for r in longo)[len(longo)//2] if longo else None)
    print('  text chars max over all',max(len(r['text']) for r in rs),'usd total %.4f'%sum(r['usd'] for r in rs))
