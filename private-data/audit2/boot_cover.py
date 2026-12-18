"""Coverage of the pilot's stratified percentile bootstrap (grade.bootstrap's design) on synthetic data.
10 strata of 10 units (Circa pairs) and 2 strata of 50 units (challenge). Synthetic draws only."""
import numpy as np
rng = np.random.default_rng(0)
def coverage(strata, per, reps=4000, draws=2000, dist="normal"):
    miss_low = miss_high = 0
    for _ in range(reps):
        if dist == "normal":
            x = rng.standard_normal((strata, per))
        else:  # skewed, like squared-error loss gaps
            x = rng.exponential(1.0, (strata, per)) - 1.0
        idx = rng.integers(0, per, (draws, strata, per))
        boot = np.take_along_axis(np.broadcast_to(x, (draws, strata, per)), idx, axis=2).mean(axis=(1, 2))
        boot.sort()
        lo, hi = boot[int(draws * .025)], boot[int(np.ceil(draws * .975)) - 1]
        miss_low += hi < 0   # interval entirely below the true mean 0, a false pass
        miss_high += lo > 0
    return round(miss_low / reps, 4), round(miss_high / reps, 4)
for dist in ("normal", "skewed"):
    print(dist, "10x10 false-pass rate (nominal .025):", coverage(10, 10, dist=dist)[0],
          "| 2x50:", coverage(2, 50, dist=dist)[0])
