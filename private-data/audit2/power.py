"""Families needed for a +/-0.10 interval on a model's mean shift gap, by readers per version.
Assumptions (hypothesis): reader share near .5, true family-level gap SD sigma, normal approx."""
import math
for sigma in (0.15, 0.25):
    for R in (5, 10, 15, 20, 30):
        var = sigma**2 + 2 * 0.25 / R
        K = math.ceil((1.96 * math.sqrt(var) / 0.10) ** 2)
        judg = K * 6 * R
        print(f"sigma {sigma} readers/version {R:2d} families {K:3d} reader-judgments {judg:5d}")
# cost: seconds per judgment (3 questions + short chat) and Prolific fee
for secs in (15, 25):
    for fee, name in ((1.333, "academic 33.3%"), (1.4286, "corporate 42.86%")):
        for judg in (2520, 5400, 13500):
            cost = judg * secs / 3600 * 12 * fee
            print(f"{judg} judgments at {secs}s, $12/h, {name}: ${cost:,.0f}")
