import json
from pathlib import Path
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
tot=diff=0; nores=0
for f in sorted((W/'hosted').glob('*.jsonl'))+sorted((W/'round2').glob('*.jsonl')):
    for l in f.open():
        r=json.loads(l)
        if r.get('status')!=200: continue
        if 'resolved' not in r: nores+=1; continue
        tot+=1; diff+= r['resolved']!=r['model']
print('ok records with resolved',tot,'resolved differs from requested',diff,'ok records without resolved',nores)
