import json,sys
from pathlib import Path
R='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench'
sys.path.insert(0,R)
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
import study_cases, forecast_task
rows=study_cases.cases('cei',str(W/'cei'))
full=forecast_task.plan('cei',rows,['full']); ans=forecast_task.plan('cei',rows,['answer'])
print('full',len(full),'answer',len(ans),'overlap',len(set(full)&set(ans)))
for m in ('opus','astra'):
    hs={json.loads(l)['hash'] for l in open(W/f'round2/{m}-cei.jsonl')}
    print(m,'in full',len(hs&set(full)),'in answer',len(hs&set(ans)))
