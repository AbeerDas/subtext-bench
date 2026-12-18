import json, sys, statistics
from pathlib import Path
REPO='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench'
sys.path.insert(0,REPO)
from forecast_task import parse, plan
from study_cases import cases
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
rows=cases('cei',W/'cei'); full=plan('cei',rows,['full'])
for p in ['openai','anthropic','sail','ollama']:
    rs=[json.loads(l) for l in open(W/'hosted'/f'{p}-cei-v2.jsonl')]
    rs=[r for r in rs if r['status']==200 and r['hash'] in full]
    print(p,'cei full prompts',len(rs),'mean input tokens',round(statistics.fmean(r['input'] for r in rs),1),'median output',statistics.median(r['output'] for r in rs))
for m in ['astra','opus']:
    rs=[json.loads(l) for l in open(W/'round2'/f'{m}-cei.jsonl')]
    assert all(r['hash'] in full for r in rs)
    long=[r for r in rs if r['output']>40]; short=[r for r in rs if r['output']<=40]
    print(m,'mean input',round(statistics.fmean(r['input'] for r in rs),1),
          'visible chars long/short',round(statistics.fmean(len(r['text']) for r in long),1) if long else None, round(statistics.fmean(len(r['text']) for r in short),1),
          'n long',len(long))
