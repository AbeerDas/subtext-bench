import json, math
R = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench"
run = json.load(open(f"{R}/results/runs/2026-12-17-strong-emotion.json"))["models"]
per = {k: m["run"]["usd"] / m["run"]["returned"] for k, m in run.items()}
print("cost per CEI prompt", {k: round(v, 5) for k, v in per.items()})
# frontier check: 400 prompts per model (200 pair rows + 200 challenge rows); rates from frontier.py SPECS
opus = per["opus"]; astra = per["astra"]
est = {"astra": astra * 400, "opus55": opus * 400, "carbon": opus * 400, "fable52": opus * 400 * 2.5, "haiku45": 0.05}
print("frontier estimate by scaling emotion run", {k: round(v, 2) for k, v in est.items()}, "total", round(sum(est.values()), 2))
spent, step1, step4, step6, step7 = 1.99, 4.6, 14.7, (59, 62), 7.5
for f in (sum(est.values()), 15):
    lo = spent + step1 + step4 + step6[0] + step7 + f
    hi = spent + step1 + step4 + step6[1] + step7 + f
    print(f"total with frontier {f:.2f}: {lo:.1f} to {hi:.1f} against hard stop 95 and ceiling 100")
print("roadmap sum without frontier", spent + step1 + step4 + step6[0] + step7, spent + step1 + step4 + step6[1] + step7)
# pilot challenge losses vs half yes / half no yardstick
p = json.load(open(f"{R}/results/pilot.json"))["tasks"]["contrast"]["direct"]
half = [r for r in json.load(open(f"{R}/results/references.json"))["tests"]["contrast"]["references"] if r["key"] == "half_yes_no"][0]["loss"]
print("half yes no", round(half, 3), {k: round(v["views"]["full"]["loss"] - half, 3) for k, v in p.items()})
# RQ1 precision: discrimination = flip rate on flips minus flip rate on stable pairs, one model, normal approx
for nf, ns in ((46, 49), (90, 90), (92, 92)):
    for pf, ps in ((0.4, 0.15), (0.5, 0.2)):
        se = math.sqrt(pf * (1 - pf) / nf + ps * (1 - ps) / ns)
        print(f"flips {nf} stable {ns} assumed rates {pf}/{ps}: half-width {1.96*se:.3f}")
