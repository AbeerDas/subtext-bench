import sys, math
sys.argv = ["x"]
exec(open(__file__.replace("m21_skeptic2.py", "m21_skeptic.py")).read().split("z = 1.959964")[0])
t44 = 2.0154
for p in deltas:
    d = deltas[p]; m = fmean(d.values())
    lo, hi = boot(d, sit, False)
    vw, vs, vr, v2 = cgm(d)
    print(f"{p}: writer-only boot 4dp [{lo:+.4f},{hi:+.4f}]; CGM two-way with t(44) [{m - t44*math.sqrt(v2):+.4f},{m + t44*math.sqrt(v2):+.4f}]; situation-only cluster CI [{m - t44*math.sqrt(vs):+.4f},{m + t44*math.sqrt(vs):+.4f}]")
