"""Aggregate-only: output token counts for valid vs invalid answers, to see whether any model reasoned."""
import json, sys, statistics, collections
from pathlib import Path
sys.path.insert(0,'/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench')
from forecast_task import parse
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
for f in ['hosted/anthropic-cei-v2.jsonl','hosted/sail-cei-v2.jsonl','hosted/openai-cei-v2.jsonl','hosted/ollama-cei-v2.jsonl','round2/astra-cei.jsonl','round2/opus-cei.jsonl']:
    rs=[r for r in map(json.loads,open(W/f)) if r['status']==200]
    good=[r['output'] for r in rs if parse(r['text'],8) is not None]
    bad=[r['output'] for r in rs if parse(r['text'],8) is None]
    tl=[len(r['text']) for r in rs]
    print(f,'valid out tokens median',statistics.median(good),'min',min(good),'max',max(good),'| invalid out tokens',sorted(bad),'| text chars median',statistics.median(tl),'| model',collections.Counter(r.get('resolved') or r.get('model') for r in rs).most_common(2))
