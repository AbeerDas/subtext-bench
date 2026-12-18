"""Rebuild forecasts without the stats cache and compare with it. Aggregates only."""
import json, pickle, sys
from pathlib import Path
sys.path.insert(0, '/private/tmp/claude-501/-Users-abeerdas-Library-Application-Support-Claude-scratch-workspaces-afa169ef-8d36-4013-8431-09abc8838324-8e28150f-a97d-4e17-bc97-b6796ab50916-scratch-2026-12-18-14eb70/c970d713-2d35-450b-acab-da1d4d13a7af/scratchpad/audit/stats_lens')
import sload
sload.CACHE = Path(__file__).with_name('fresh_cache.pkl')
if sload.CACHE.exists(): sload.CACHE.unlink()
fresh = sload.load()
old = pickle.loads(Path(sload.__file__).with_name('stats_cache.pkl').read_bytes())
for t in fresh:
    same_rows = [r.key for r in fresh[t]['rows']] == [r.key for r in old[t]['rows']] and \
        all(a.counts == b.counts for a, b in zip(fresh[t]['rows'], old[t]['rows']))
    same_preds = fresh[t]['preds'] == old[t]['preds']
    nrows = len(fresh[t]['rows']); votes = sorted({sum(r.counts) for r in fresh[t]['rows']})
    print(t, 'rows', nrows, 'votes/item', votes, 'models', list(fresh[t]['preds']), 'rows same', same_rows, 'preds same', same_preds)
