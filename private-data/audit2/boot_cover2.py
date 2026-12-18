"""False-pass rate of grade.bootstrap's design (10 strata x 10 pairs) when per-pair gaps have skew about +1,
the pilot's observed skew against the word counter. Synthetic draws only."""
import numpy as np
rng = np.random.default_rng(1)
def rate(shape, strata=10, per=10, reps=6000, draws=2000):
    fp = 0
    for _ in range(reps):
        x = rng.gamma(shape, 1.0, (strata, per)) - shape   # mean 0, skew 2/sqrt(shape)
        idx = rng.integers(0, per, (draws, strata, per))
        boot = np.take_along_axis(np.broadcast_to(x, (draws, strata, per)), idx, axis=2).mean(axis=(1, 2))
        boot.sort()
        fp += boot[int(np.ceil(draws * .975)) - 1] < 0
    return fp / reps
for shape in (4.0, 2.0, 1.0):
    print(f"skew {2/np.sqrt(shape):.2f}: one-sided false-pass rate {rate(shape):.4f} (nominal 0.025)")
