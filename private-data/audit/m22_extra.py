import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "m22_verify.py")).read().split("off = candidates")[0])
off = candidates("contrast-v1")
sel = cx.select(rows, panels, dev)
official_rows = {k for _, i, j in sel for k in (i, j)}
shift_rows = {k for g, i, j in sel if g == "shift" for k in (i, j)}
pool_rows = {k for p in off for k in p}
print("pool rows", len(pool_rows), "already in official shifts", len(pool_rows & shift_rows),
      "already in official controls", len(pool_rows & (official_rows - shift_rows)),
      "new rows needed", len(pool_rows - official_rows))
