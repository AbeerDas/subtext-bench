"""Build the brief for skeptic.py from committed aggregate files only, with model names replaced by codes.

python3.12 skeptic_brief.py ../outputs/subtext-bench round5/skeptic-brief-methods.md > round5/skeptic-brief.md
"""
import json
import sys
from pathlib import Path

from lineup_aggregate import LABELS

CODES = {"gpt41mini": "P1", "haiku45": "P2", "deepseek": "P3", "gemma": "P4", "4omini": "O1", "4o": "O2",
         "opus45": "O3", "astra": "F1", "opus55": "F2", "carbon": "F3", "fable52": "F4"}
# Which codes share a family with the model that ran the analysis, so the reviewer can look for self-serving framing.
SAME_FAMILY = ["P2", "O3", "F2", "F4"]


def f3(x):
    return f"{x:+.3f}" if x < 0 or x > 0 else "0.000"


def main(repo, methods):
    repo = Path(repo)
    refs = {t: {r["key"]: r["loss"] for r in v["references"]} for t, v in json.loads((repo / "results/references.json").read_text())["tests"].items()}
    out = [Path(methods).read_text(), "\n## Yardstick scores\n"]
    for task, r in refs.items():
        out.append(f"- {task}: " + ", ".join(f"{k} {v:.3f}" for k, v in r.items()))
    out.append(f"\nCodes {', '.join(SAME_FAMILY)} are from the same model family as the model that ran the analysis.\n")
    out.append("## Scores with shuffled answer orders, every model\n")
    for task in ("pairs", "contrast", "cei", "csc"):
        run = json.loads((repo / f"results/runs/2026-12-18-shuffled-{task}.json").read_text())
        out.append(f"\n### {task}, {len(run['models'])} models, yardstick gaps are model minus yardstick with 95% interval\n")
        for key, m in sorted(run["models"].items(), key=lambda x: x[1]["views"]["full"]["loss"]):
            v, gaps = m["views"]["full"], run["comparison"][key]
            line = f"- {CODES[key]} ({'thinking off, temperature 0' if m['settings'].startswith('Pilot') else 'lowest thinking, default sampling'}) score {v['loss']:.3f}, unusable {v['invalid']}. "
            line += "; ".join(f"vs {k} {f3(g['delta'])} [{g['interval'][0]:.3f}, {g['interval'][1]:.3f}]" for k, g in gaps.items())
            if task == "contrast":
                s = m["by_screen"]
                line += f". Flips both right {s['shift']['both_reversed']} of {s['shift']['reversals']}, stable both right {s['stable']['both_stable']} of {s['stable']['same_majority']}"
            out.append(line)
    bridge = json.loads((repo / "results/diagnostics/2026-12-18-order-bridge.json").read_text())
    out.append("\n## Fixed against shuffled order, same model and items, shuffled minus fixed\n")
    out.append(bridge["rule"] + "\n")
    for key, m in bridge["models"].items():
        out.append(f"- {CODES[key]}: " + "; ".join(f"{t} {v['loss_fixed']:.3f} to {v['loss_shuffled']:.3f}, {f3(v['shuffled_minus_fixed'])} [{v['interval'][0]:.3f}, {v['interval'][1]:.3f}]{' material' if v['material'] else ''}" for t, v in m["tasks"].items()))
    out.append(f"- Pairs of models whose order swapped, by test: " + "; ".join(f"{t} {len(p)}" for t, p in bridge["reversed_pairs"].items()))
    lean = json.loads((repo / "results/diagnostics/2026-12-18-position-lean.json").read_text())
    out.append(f"\n## Harness check and position lean\n\n{lean['rule']} Mismatched records {lean['mismatched_records']} of {sum(m['records'] for m in lean['models'].values())}.\n")
    for key, m in lean["models"].items():
        out.append(f"- {CODES[key]}: slot excess " + " ".join(f"{s['excess']:+.3f}" for s in m["slots"]) + f". Clear lean in slots {m['lean_slots'] or 'none'}")
    listener = json.loads((repo / "results/diagnostics/2026-12-18-listener.json").read_text())
    out.append(f"\n## Speaker or listener wording on emotions\n\n{listener['summary']} {listener['rule']}\n")
    for key, m in listener["models"].items():
        out.append(f"- {CODES[key]}: speaker {m['loss_speaker']:.3f}, listener {m['loss_listener']:.3f}, change {f3(m['listener_minus_speaker'])} [{m['interval'][0]:.3f}, {m['interval'][1]:.3f}], unanimous matched {m['unanimous_hits_speaker']} then {m['unanimous_hits_listener']} of {m['unanimous']}. Speaker answers came a day earlier.")
    subset = repo / "results/diagnostics/2026-12-18-order-subset.json"
    if subset.exists():
        d = json.loads(subset.read_text())
        out.append(f"\n## Repeat and reversed list on a fixed subset\n\n{d['summary']}\n")
        def cell(t, v):
            again = f"asked again moved {v['repeat_noise_tv']:.2f}, " if v.get("repeat_noise_tv") is not None else ""
            return (f"{t} {again}reversed moved {v['order_shift_tv']:.2f}, score change "
                    f"{f3(v['reverse_minus_repeat'])} [{v['interval'][0]:.3f}, {v['interval'][1]:.3f}]")
        for key, m in d["models"].items():
            out.append(f"- {CODES[key]}: " + "; ".join(cell(t, v) for t, v in m["tasks"].items()))
    out.append("""
## Claims to test

1. The frontier check passed. All four F models clearly beat the reply-only word counter on indirect answers and half yes, half no on flipped meaning, so these public tests separate strong readers of indirect answers from weak ones.
2. A fixed answer order flattered the seven fixed-order models on the two Circa tests. Under the rule written beforehand, answer order is a headline measurement finding and fixed-order tables become history.
3. The drop is not a scoring bug. Some models lean away from the last-listed slot, which the fixed order hid because a rare answer sat last, but position alone doesn't explain every drop.
4. With shuffled orders, only the F models clearly beat the word counter on indirect answers. O3 ties it and the other six lose to it.
5. On flipped meaning, the F models get both sides of 40 to 43 of 46 flips right, O3 gets 24, and the others get 3 to 18.
6. The emotion test, as scored, mostly measures overconfidence. No model beats the within-type mix or the even split, so emotion is reported as a diagnostic, never a ranking.
7. On sarcasm, F2, F4 and F1 clearly beat the best yardstick and the rest tie or lose.
8. Changing the one word 'speaker' to 'listener' in the emotion question clearly improves three of four models, two frontier models by .13 and .25, and F1's listener score beats every emotion yardstick. Under the frozen rule the gate fires, so the main run asks every model both wordings. A likely reason is that the emotion dataset's readers judged the listener, since its instructions say speaker and its example screen says listener.
11. The four F models barely move when the answer list is reversed, while the fixed-order models move far more than their run-to-run noise, so small models lean on answer order and frontier models read past it.
9. The results do not favour the analysing model's own family.
10. Next, the study freezes a version 3 protocol and runs a larger lineup on the same four tests, and separately builds a human-rated set for the reluctant-yes question, starting with the owner writing and self-labelling replies in assigned stances.
""")
    text = "\n".join(out)
    # Rules and summaries copied from the result files name models, so every name becomes its code.
    for key, (label, _) in sorted(LABELS.items(), key=lambda x: -len(x[1][0])):
        text = text.replace(label, CODES[key])
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:])
