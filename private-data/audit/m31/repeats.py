import json
from pathlib import Path
from collections import defaultdict
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
for p in ['anthropic','openai','sail','ollama']:
    by=defaultdict(list)
    for f in sorted((W/'hosted').glob(f'{p}-*.jsonl')):
        for l in f.open():
            r=json.loads(l)
            if r.get('status')==200 and 'input_sha' in r: by[r['input_sha']].append(r.get('text'))
    multi=[v for v in by.values() if len(v)>1]
    same=sum(len(set(v))==1 for v in multi)
    print(p,'prompts sent more than once',len(multi),'identical text every time',same)
