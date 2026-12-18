import json,hashlib,os,sys
from pathlib import Path
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
from study_cases import cases,stamp
from forecast_task import plan
jobs=plan('cei',cases('cei',W/'cei'),['full'])
r2={json.loads(l)['hash'] for l in (W/'round2'/'opus-cei.jsonl').open()}
print('round2 plan size',len(jobs),'opus hashes in plan',len(r2&set(jobs)))
sha={hashlib.sha256(t.encode()).hexdigest() for t in jobs.values()}
for p in ['anthropic','openai']:
    pil={json.loads(l)['input_sha'] for l in (W/'hosted'/f'{p}-cei-v2.jsonl').open()}
    print(p,'pilot cei distinct prompts',len(pil),'overlap with round2 prompts',len(sha&pil))
