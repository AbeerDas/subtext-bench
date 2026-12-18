"""Aggregate-only: shape of Gemma's invalid reply-only Circa answers and invalid-array totals per file."""
import json,re,sys,os,collections
sys.path.insert(0,'/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench')
from forecast_task import parse,prompt
from study_cases import cases,stamp
from pathlib import Path
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
rows=cases('pairs',os.path.expanduser('~/Downloads/circa-data.tsv'))
txt={r['hash']:r['text'] for r in map(json.loads,open(W/'hosted/ollama-pairs-v2.jsonl')) if r['status']==200}
for v in ['answer','qa']:
    seen=set();info=collections.Counter()
    for r in rows:
        h=stamp(prompt('pairs',r,v))
        if h in seen: continue
        seen.add(h); t=txt[h]
        if parse(t,8) is None:
            m=re.search(r'\[[^\[\]]*\]',t)
            info['prose, no array' if not m else ('all zeros' if sum(json.loads(m.group(0)))==0 else f'total {sum(json.loads(m.group(0)))}')]+=1
    print('gemma',v,'distinct prompts',len(seen),dict(info))
for f in ['hosted/anthropic-cei-v2.jsonl','hosted/sail-cei-v2.jsonl','hosted/ollama-contrast-v2.jsonl','round2/opus-cei.jsonl']:
    s=[]
    for r in map(json.loads,open(W/f)):
        if r['status']==200 and parse(r['text'],8) is None:
            m=re.search(r'\[[^\[\]]*\]',r['text']); s.append(sum(json.loads(m.group(0))) if m else None)
    print(f,'invalid totals',sorted(s,key=str))
