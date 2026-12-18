"""Aggregates only: bootstrap SE of each model's own loss against SE of paired gaps between models."""
import sys
from itertools import combinations
import numpy as np
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])
from sload import load
from stats1 import item_losses, boot_draws
d = load()
for task, v in d.items():
    rows, ms = v['rows'], list(v['preds'])
    L = {m: item_losses(rows, v['preds'][m]['full']) for m in ms}
    lv = [boot_draws(rows, L[m]).std() for m in ms]
    df = [boot_draws(rows, L[a] - L[b]).std() for a, b in combinations(ms, 2)]
    print(f"{task}: models {len(ms)}, median SE of one model's loss {np.median(lv):.4f}, median SE of a paired gap {np.median(df):.4f}, "
          f"width of two-level overlap check vs gap interval {2*np.median(lv)/np.median(df):.2f}x")
