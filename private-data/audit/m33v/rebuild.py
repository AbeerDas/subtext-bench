import json,sys
from pathlib import Path
R='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench'
sys.path.insert(0,R)
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
import study_cases, forecast_task
from study_cases import stamp
rows=study_cases.cases('cei',str(W/'cei'))
full=forecast_task.plan('cei',rows,['full'])
def score(m,build):
    rs=[json.loads(l) for l in open(W/f'round2/{m}-cei.jsonl')]
    return sum(stamp(build(full[r['hash']]))==r['request_hash'] for r in rs),len(rs)
msg=lambda t:[dict(role='user',content=t)]
cands={
 'astra: docs-only guess (effort low, cap 1024 as max_completion_tokens, no store)':('astra',lambda t:dict(model='gpt-6.3-astra',messages=msg(t),reasoning_effort='low',max_completion_tokens=1024)),
 'astra: + store=False (pilot doc)':('astra',lambda t:dict(model='gpt-6.3-astra',messages=msg(t),reasoning_effort='low',max_completion_tokens=1024,store=False)),
 'astra: max_tokens name instead':('astra',lambda t:dict(model='gpt-6.3-astra',messages=msg(t),reasoning_effort='low',max_tokens=1024,store=False)),
 'opus: thinking adaptive guess':('opus',lambda t:dict(model='claude-opus-5-5',messages=msg(t),max_tokens=1024)),
 'opus: output_config effort low':('opus',lambda t:dict(model='claude-opus-5-5',messages=msg(t),max_tokens=1024,output_config={'effort':'low'})),
}
for k,(m,b) in cands.items(): print(k, '%d/%d'%score(m,b))
