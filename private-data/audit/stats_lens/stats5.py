"""How much the loss itself moves under an unchanged repeat and under reversed label order (10 Circa rows)."""
import json
from pathlib import Path
import numpy as np
import grade
from forecast_task import parse
from sload import load, NAMES
W = Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
d = load()
rows = d['pairs']['rows'][:20:2]
for m in ('openai', 'anthropic', 'sail', 'ollama'):
    orig = d['pairs']['preds'][m]['full']
    recs = [json.loads(l) for l in (W/'hosted'/f'{m}-diagnostics.jsonl').open()]
    rep = {r['i']: r['text'] for r in recs if r['group'] == 'repeat'}
    rev = {r['i']: r['text'] for r in recs if r['group'] == 'reverse'}
    out = {}
    for name, texts, flip in (('repeat', rep, False), ('reverse', rev, True)):
        dl, n = [], 0
        for i, row in enumerate(rows):
            v = parse(texts[i], 8)
            if v is None or orig[row.key] is None: continue
            q = [x/100 for x in (v[::-1] if flip else v)]
            dl.append(grade.loss(q, row.counts) - grade.loss(orig[row.key], row.counts)); n += 1
        dl = np.array(dl)
        out[name] = f"n={n} mean dLoss {dl.mean():+.3f} mean|dLoss| {abs(dl).mean():.3f} max|dLoss| {abs(dl).max():.3f}"
    print(NAMES[m], '|', out['repeat'], '||', out['reverse'])
# reference: per-item SD of full-view loss for each model on the 200 pairs rows
for m in ('openai', 'anthropic', 'sail', 'ollama'):
    L = np.array([grade.loss(d['pairs']['preds'][m]['full'][r.key], r.counts) for r in d['pairs']['rows']])
    print(NAMES[m], f"item-level SD of full loss {L.std(ddof=1):.3f}")
