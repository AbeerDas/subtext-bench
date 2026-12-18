import json,sys
from pathlib import Path
from statistics import fmean
R='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench'
sys.path.insert(0,R)
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
from forecast_task import parse
for p in ['openai','anthropic','sail','ollama']:
    orig={}
    for l in open(W/f'hosted/{p}-pairs-v2.jsonl'):
        r=json.loads(l)
        if r['status']==200: orig[r['input_sha']]=r['text']
    tv=[];half=[];miss=0
    for l in open(W/f'hosted/{p}-diagnostics.jsonl'):
        r=json.loads(l)
        if r.get('group')!='repeat' or r['status']!=200: continue
        a=parse(orig.get(r['input_sha']),8); b=parse(r['text'],8)
        if a is None or b is None: miss+=1; continue
        a=[x/100 for x in a]; b=[x/100 for x in b]
        tv.append(sum(abs(x-y) for x,y in zip(a,b))/2)
        half.append(sum((x-y)**2 for x,y in zip(a,b))/2)
    print(f'{p:9s} pairs={len(tv)} skipped={miss} meanTV={fmean(tv):.3f} noise_penalty(half sq dist)={fmean(half):.4f} max={max(half):.4f}')
