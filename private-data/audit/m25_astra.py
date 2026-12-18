"""Aggregate-only: Astra and GPT-4.1 mini recorded output tokens vs visible answer size."""
import json, statistics, collections
from pathlib import Path
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
for f in ['round2/astra-cei.jsonl','hosted/openai-cei-v2.jsonl','round2/opus-cei.jsonl']:
    rs=[r for r in map(json.loads,open(W/f)) if r['status']==200]
    # visible pieces: count numbers+commas+brackets as crude token estimate
    est=[r['text'].count(',')*2+3 for r in rs]
    extra=[r['output']-e for r,e in zip(rs,est)]
    print(f,'output tokens dist',sorted(collections.Counter(r['output'] for r in rs).items())[:8],'... n>25:',sum(r['output']>25 for r in rs),'| output minus crude visible estimate: median',statistics.median(extra),'max',max(extra),'| has spaces',sum(' ' in r['text'] for r in rs))
