import json,sys
from pathlib import Path
R='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench'
sys.path.insert(0,R)
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
import external, study_cases as sc
plan,_=external.build_plan('cei',str(W/'cei'))
print('cei plan type',type(plan).__name__,'n',len(plan))
keys=list(plan)
# figure out view of each prompt
sample=plan[keys[0]] if isinstance(plan,dict) else None
print('value type',type(sample).__name__)
def load(f):
    return [json.loads(l) for l in open(f)]
pil=load(W/'hosted/anthropic-cei-v2.jsonl')
print('pilot records',len(pil),'keys',sorted(pil[0]))
for m in ('opus','astra'):
    rs=load(W/f'round2/{m}-cei.jsonl')
    hs={r['hash'] for r in rs if r['status']==200}
    print(m,'records',len(rs),'ok',len(hs),'in plan',len(hs&set(keys)),'in pilot',len(hs&{r['hash'] for r in pil}),'keys',sorted(rs[0]))
