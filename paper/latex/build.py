"""Build the LaTeX paper's figures and tables from the committed aggregates in results/.

../../work/plots/bin/python paper/latex/build.py     needs Matplotlib, which the plots environment in the setup guide has
Then compile with tectonic paper/latex/main.tex, or upload the paper/latex folder to Overleaf.

Every number in a figure or generated table is read from results/runs, results/diagnostics or results/references.json,
so a new run file changes the paper by rebuilding, never by retyping.
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("pdf")
import matplotlib.pyplot as plt  # noqa: E402  The backend has to be chosen before pyplot loads.

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RESULTS = ROOT / "results"
FIGURES, TABLES = HERE / "figures", HERE / "generated"

# Two categorical slots from the validated reference palette, the third only where three arms are compared.
FRONTIER, OLDER, THIRD = "#2a78d6", "#eb6834", "#1baf7a"
INK, MUTED, GRID, REF = "#0b0b0b", "#52514e", "#e4e3df", "#8a8986"
TESTS = {"pairs": "Indirect answers", "contrast": "Flipped meaning", "cei": "Emotions", "csc": "Sarcasm"}
FRONTIER_KEYS = ("astra", "opus55", "carbon", "fable52")
# The yardstick each test's figure and table compares against, the strongest that uses no language model.
PRIMARY = {"pairs": "word_counter_reply", "contrast": "word_counter_reply", "cei": "type_mix", "csc": "situation_rate"}

plt.rcParams.update({
    "font.family": "sans-serif", "font.size": 7.5, "axes.titlesize": 8, "axes.labelsize": 7.5,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.edgecolor": GRID, "axes.linewidth": .8,
    "xtick.color": MUTED, "ytick.color": INK, "axes.labelcolor": MUTED, "axes.titlecolor": INK,
    "legend.fontsize": 7, "legend.frameon": False, "pdf.fonttype": 42,
})


def load(path):
    return json.loads((ROOT / path).read_text("utf-8"))


def short(x, places=3):
    """A loss or gap as the paper prints it, .281 or −.107."""
    text = f"{abs(x):.{places}f}".lstrip("0") if abs(x) < 1 else f"{abs(x):.{places}f}"
    return ("−" if x < 0 else "") + text


def tex(x, places=3):
    return short(x, places).replace("−", "$-$")


def axes_style(ax, zero=None):
    ax.grid(axis="x", color=GRID, linewidth=.6)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)
    if zero is not None:
        ax.axvline(zero, color=MUTED, linewidth=.9, zorder=1)


def groups():
    """Each model's group as the shuffled run files record it, pilot, older, frontier or lineup."""
    run = load("results/runs/2026-12-18-shuffled-pairs.json")["models"]
    return {k: m.get("group", "frontier" if k in FRONTIER_KEYS else "older") for k, m in run.items()}


def colour(key):
    group = groups().get(key, "frontier" if key in FRONTIER_KEYS else "older")
    return {"frontier": FRONTIER, "lineup": THIRD}.get(group, OLDER)


def height(rows, extra=1.0):
    return extra + .17 * rows


GROUP_HANDLES = [plt.Line2D([], [], marker="o", linestyle="", color=FRONTIER, markersize=4.5, label="Frontier model, low thinking"),
                 plt.Line2D([], [], marker="o", linestyle="", color=OLDER, markersize=4.5, label="Older or pilot model, thinking off"),
                 plt.Line2D([], [], marker="o", linestyle="", color=THIRD, markersize=4.5, label="Current lineup, before the freeze"),
                 plt.Line2D([], [], marker="o", linestyle="", color=MUTED, markerfacecolor="white", markersize=4.5,
                            label="Hollow, 95% interval reaches zero")]


def legend_below(fig, handles, ncol=3, drop=-.06):
    fig.legend(handles=handles, loc="lower center", ncol=ncol, bbox_to_anchor=(.5, drop))


def save(fig, name):
    FIGURES.mkdir(exist_ok=True)
    fig.savefig(FIGURES / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)


def gap_panel(ax, run, task, title):
    yard = PRIMARY[task]
    rows = sorted(run["models"], key=lambda k: run["comparison"][k][yard]["delta"], reverse=True)
    for i, key in enumerate(rows):
        g = run["comparison"][key][yard]
        clear = g["interval"][1] < 0 or g["interval"][0] > 0
        ax.plot(g["interval"], [i, i], color=colour(key), linewidth=1.4, solid_capstyle="round", zorder=2)
        ax.plot([g["delta"]], [i], marker="o", markersize=5, color=colour(key),
                markerfacecolor=colour(key) if clear else "white", markeredgewidth=1.2, zorder=3)
    ax.set_yticks(range(len(rows)), [run["models"][k]["label"] for k in rows])
    ax.set_title(title, loc="left")
    ax.set_xlabel("Model loss minus yardstick loss (left is better)")
    axes_style(ax, zero=0)


def figure_gaps():
    """Each model's gap to the reply-only word counter on the two Circa tests, with 95% intervals."""
    rows = len(load("results/runs/2026-12-18-shuffled-pairs.json")["models"])
    fig, axes = plt.subplots(1, 2, figsize=(6.5, height(rows, 1.0)), sharey=False)
    for ax, task in zip(axes, ("pairs", "contrast")):
        run = load(f"results/runs/2026-12-18-shuffled-{task}.json")
        gap_panel(ax, run, task, f"{TESTS[task]}, against the reply-only word counter")
    fig.tight_layout(w_pad=2)
    legend_below(fig, GROUP_HANDLES, ncol=2, drop=-.07)
    save(fig, "gaps-circa")


def dumbbell(ax, rows, first, second, title, refs=()):
    """rows of (label, key, first value, second value). Hollow is the first condition, filled the second."""
    for i, (label, key, a, b) in enumerate(rows):
        ax.plot([a, b], [i, i], color=colour(key), linewidth=1.2, alpha=.55, zorder=2)
        ax.plot([a], [i], marker="o", markersize=5, color=colour(key), markerfacecolor="white", markeredgewidth=1.2, zorder=3)
        ax.plot([b], [i], marker="o", markersize=5, color=colour(key), zorder=3)
    for n, (value, name) in enumerate(sorted(refs)):
        ax.axvline(value, color=REF, linewidth=.9, linestyle=(0, (3, 2)), zorder=1)
        ax.text(value, len(rows) - .05 + .75 * n, name, color=MUTED, fontsize=6.5, ha="center", va="bottom",
                backgroundcolor="white")
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.set_ylim(-.7, len(rows) + .25 + .75 * len(refs))
    ax.set_title(title, loc="left")
    axes_style(ax)


def condition_handles(first, second):
    return [plt.Line2D([], [], marker="o", linestyle="", color=MUTED, markerfacecolor="white", markersize=4.5, label=first),
               plt.Line2D([], [], marker="o", linestyle="", color=MUTED, markersize=4.5, label=second),
               plt.Line2D([], [], marker="s", linestyle="", color=FRONTIER, markersize=4.5, label="Frontier"),
               plt.Line2D([], [], marker="s", linestyle="", color=OLDER, markersize=4.5, label="Older or pilot"),
               plt.Line2D([], [], marker="s", linestyle="", color=THIRD, markersize=4.5, label="Current lineup")]


def figure_order():
    """Fixed-order loss against shuffled-order loss on the same items, for every model with both."""
    bridge = load("results/diagnostics/2026-12-18-order-bridge.json")["models"]
    frontier = load("results/diagnostics/2026-12-18-frontier-order.json")["models"]
    fig, axes = plt.subplots(1, 2, figsize=(6.5, 2.8))
    refs = load("results/references.json")["tests"]
    for ax, task in zip(axes, ("pairs", "contrast")):
        rows = []
        for key, m in bridge.items():
            v = m["tasks"][task]
            rows.append((m["label"], key, v["loss_fixed"], v["loss_shuffled"]))
        for key, m in frontier.items():
            v = m["fixed_order"].get(task)
            if v:
                rows.append((m["label"], key, v["loss_fixed"], v["loss_shuffled"]))
        rows.sort(key=lambda r: r[3], reverse=True)
        counter = next(r["loss"] for r in refs[task]["references"] if r["key"] == "word_counter_reply")
        dumbbell(ax, rows, "fixed", "shuffled", f"{TESTS[task]}, fixed then shuffled order",
                 refs=[(counter, "word counter")])
        ax.set_xlabel("Loss, lower is better")
    fig.tight_layout(w_pad=2)
    legend_below(fig, condition_handles("Fixed answer order", "Shuffled answer order"), ncol=4)
    save(fig, "order")


def figure_listener():
    """Speaker against listener wording on the emotion test, same day and same shuffled orders."""
    d = load("results/diagnostics/2026-12-18-listener-same-day.json")["models"]
    refs = {r["key"]: r["loss"] for r in load("results/references.json")["tests"]["cei"]["references"]}
    rows = sorted(((m["label"], k, m["loss_speaker"], m["loss_listener"]) for k, m in d.items()), key=lambda r: r[3], reverse=True)
    fig, ax = plt.subplots(figsize=(6.5, height(len(rows), 1.2)))
    dumbbell(ax, rows, "speaker", "listener", "Emotions, asking about the speaker then the listener",
             refs=[(refs["type_mix"], "within-type mix"), (refs["even_split"], "even split"),
                   (refs["readers_each_other"], "readers, each other")])
    ax.set_xlabel("Loss, lower is better")
    fig.tight_layout()
    legend_below(fig, condition_handles("Speaker wording", "Listener wording"), ncol=5, drop=-.04)
    save(fig, "listener")


def figure_thinking():
    """The settings bridge on flipped meaning, three settings for two models, beside the frontier range."""
    d = load("results/diagnostics/2026-12-18-settings-bridge.json")["models"]
    shuffled = load("results/runs/2026-12-18-shuffled-contrast.json")["models"]
    front = [shuffled[k] for k in FRONTIER_KEYS]
    lo, hi = min(m["views"]["full"]["loss"] for m in front), max(m["views"]["full"]["loss"] for m in front)
    flo = min(m["by_screen"]["shift"]["both_reversed"] for m in front)
    fhi = max(m["by_screen"]["shift"]["both_reversed"] for m in front)
    pilot_flips = {k: shuffled[k]["by_screen"]["shift"]["both_reversed"] for k in ("opus45", "haiku45")}
    arms = [("pilot", "Thinking off, temperature 0", OLDER), ("policy", "Thinking off, default sampling", THIRD),
            ("think", "Thinking on, 1,024-token budget", FRONTIER)]
    fig, axes = plt.subplots(1, 2, figsize=(6.5, 1.9))
    labels = []
    for j, key in enumerate(("opus45", "haiku45")):
        m = d[key]
        contrast = {arm: m["arms"][arm]["contrast"] for arm in ("policy", "think")}
        values = {"pilot": contrast["policy"]["loss_pilot"], "policy": contrast["policy"]["loss"], "think": contrast["think"]["loss"]}
        flips = {"pilot": pilot_flips[key], "policy": contrast["policy"]["flips_both_right"],
                 "think": contrast["think"]["flips_both_right"]}
        for offset, (arm, _, col) in zip((.22, 0, -.22), arms):
            axes[0].plot([values[arm]], [j + offset], marker="o", markersize=5.5, color=col, zorder=3)
            axes[1].plot([flips[arm]], [j + offset], marker="o", markersize=5.5, color=col, zorder=3)
        labels.append(m["label"])
    axes[0].axvspan(lo, hi, color=FRONTIER, alpha=.10, zorder=1, linewidth=0)
    axes[0].text((lo + hi) / 2, 1.45, "frontier range", color=MUTED, fontsize=6.5, ha="center")
    axes[1].axvspan(flo, fhi, color=FRONTIER, alpha=.10, zorder=1, linewidth=0)
    axes[1].text((flo + fhi) / 2, 1.45, "frontier range", color=MUTED, fontsize=6.5, ha="right")
    for ax, title, xlabel in ((axes[0], "Flipped meaning, loss", "Loss, lower is better"),
                              (axes[1], "Flipped pairs with both sides right", "Out of 46, higher is better")):
        ax.set_yticks([0, 1], labels)
        ax.set_ylim(-.6, 1.8)
        ax.set_title(title, loc="left")
        ax.set_xlabel(xlabel)
        axes_style(ax)
    axes[1].set_xlim(0, 46)
    fig.tight_layout(w_pad=2)
    legend_below(fig, [plt.Line2D([], [], marker="o", linestyle="", color=c, markersize=5, label=l) for _, l, c in arms], drop=-.14)
    save(fig, "thinking")


def figure_sarcasm():
    run = load("results/runs/2026-12-18-shuffled-csc.json")
    fig, ax = plt.subplots(figsize=(3.4, height(len(run["models"]), .9)))
    gap_panel(ax, run, "csc", "Sarcasm, against the situation rate")
    ax.set_xlabel("Loss minus yardstick (left is better)")
    fig.tight_layout()
    legend_below(fig, GROUP_HANDLES[:3], ncol=1, drop=-.1)
    save(fig, "sarcasm")


def figure_noise():
    """How far reversing the answer list moved each forecast, against how far asking again moved it."""
    subset = load("results/diagnostics/2026-12-18-order-subset.json")["models"]
    frontier = load("results/diagnostics/2026-12-18-frontier-order.json")["models"]
    fig, ax = plt.subplots(figsize=(3.0, 2.6))
    top = 0
    for key, m in subset.items():
        for v in m["tasks"].values():
            if v.get("repeat_noise_tv") is not None:
                ax.plot(v["repeat_noise_tv"], v["order_shift_tv"], "o", color=OLDER, markersize=4.5, markeredgecolor="white", markeredgewidth=.6)
                top = max(top, v["order_shift_tv"])
    for key, m in frontier.items():
        for v in m["repeat"].values():
            ax.plot(v["repeat_noise_tv"], v["reversed_shift_tv"], "o", color=FRONTIER, markersize=4.5, markeredgecolor="white", markeredgewidth=.6)
            top = max(top, v["reversed_shift_tv"])
    edge = .5
    ax.plot([0, edge / 2], [0, edge], color=REF, linewidth=.9, linestyle=(0, (3, 2)))
    ax.text(.148, .27, "twice the noise", color=MUTED, fontsize=6.5, ha="right", va="top")
    ax.set_xlim(0, .15)
    ax.set_ylim(0, edge)
    ax.set_xlabel("Asked again, share of forecast moved")
    ax.set_ylabel("List reversed, share moved")
    ax.set_title("Order shift against repeat noise", loc="left")
    ax.grid(color=GRID, linewidth=.6)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    legend_below(fig, GROUP_HANDLES[:2], ncol=1, drop=-.16)
    save(fig, "noise")


def table_main():
    """Loss on every test under shuffled orders, with each test's strongest yardstick, best model in bold."""
    runs = {t: load(f"results/runs/2026-12-18-shuffled-{t}.json") for t in TESTS}
    refs = {t: {r["key"]: r for r in load("results/references.json")["tests"][t]["references"]} for t in TESTS}
    order = sorted(runs["pairs"]["models"], key=lambda k: runs["pairs"]["models"][k]["views"]["full"]["loss"])
    lines = [r"\begin{tabular}{lrrrr}", r"\toprule",
             r"Model & Indirect answers & Flipped meaning & Emotions & Sarcasm \\", r"\midrule"]
    best = {t: min(m["views"]["full"]["loss"] for m in runs[t]["models"].values()) for t in TESTS}
    for k in order:
        cells = []
        for t in TESTS:
            m = runs[t]["models"][k]
            g = runs[t]["comparison"][k][PRIMARY[t]]
            text = tex(m["views"]["full"]["loss"])
            if g["interval"][1] < 0:
                text += r"$^{*}$"
            cells.append(r"\textbf{" + text + "}" if m["views"]["full"]["loss"] == best[t] else text)
        lines.append(runs["pairs"]["models"][k]["label"] + " & " + " & ".join(cells) + r" \\")
    lines.append(r"\midrule")
    for key, label in (("even_split", "Even split"), ("usual_mix", "Usual mix")):
        lines.append(label + " & " + " & ".join(tex(refs[t][key]["loss"]) for t in TESTS) + r" \\")
    lines.append("Strongest yardstick & " + " & ".join(tex(refs[t][PRIMARY[t]]["loss"]) for t in TESTS) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(lines)


def table_order():
    bridge = load("results/diagnostics/2026-12-18-order-bridge.json")["models"]
    frontier = load("results/diagnostics/2026-12-18-frontier-order.json")["models"]
    lines = [r"\begin{tabular}{lrrrr}", r"\toprule",
             r" & \multicolumn{2}{c}{Indirect answers} & \multicolumn{2}{c}{Flipped meaning} \\",
             r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}",
             r"Model & Fixed $\to$ shuffled & Change [95\%] & Fixed $\to$ shuffled & Change [95\%] \\", r"\midrule"]

    def cells(v):
        mark = r"$^{\dagger}$" if v["material"] else ""
        return [f"{tex(v['loss_fixed'])} $\\to$ {tex(v['loss_shuffled'])}",
                f"{tex(v['shuffled_minus_fixed'])}{mark} [{tex(v['interval'][0])}, {tex(v['interval'][1])}]"]
    for m in bridge.values():
        lines.append(m["label"] + " & " + " & ".join(cells(m["tasks"]["pairs"]) + cells(m["tasks"]["contrast"])) + r" \\")
    lines.append(r"\midrule")
    for m in frontier.values():
        if m["fixed_order"]:
            lines.append(m["label"] + " & " + " & ".join(cells(m["fixed_order"]["pairs"]) + cells(m["fixed_order"]["contrast"])) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(lines)


def table_bridge():
    d = load("results/diagnostics/2026-12-18-settings-bridge.json")["models"]
    names = {"policy": "Thinking off, default sampling", "think": "Thinking on, 1,024 tokens"}
    lines = [r"\begin{tabular}{llrrrr}", r"\toprule",
             r"Model & Setting & Emotions & Change [95\%] & Flipped meaning & Change [95\%] \\", r"\midrule"]
    for m in d.values():
        first = next(iter(m["arms"].values()))
        lines.append(f"{m['label']} & Pilot, thinking off, temperature 0 & {tex(first['cei']['loss_pilot'])} & & {tex(first['contrast']['loss_pilot'])} & \\\\")
        for arm, label in names.items():
            c, f = m["arms"][arm]["cei"], m["arms"][arm]["contrast"]
            lines.append(f" & {label} & {tex(c['loss'])} & {tex(c['minus_pilot'])} [{tex(c['interval'][0])}, {tex(c['interval'][1])}]"
                         f" & {tex(f['loss'])} & {tex(f['minus_pilot'])} [{tex(f['interval'][0])}, {tex(f['interval'][1])}] \\\\")
        lines.append(r"\addlinespace")
    lines[-1] = r"\bottomrule"
    lines.append(r"\end{tabular}")
    return "\n".join(lines)


def table_listener():
    d = load("results/diagnostics/2026-12-18-listener-same-day.json")["models"]
    rows = sorted(d.values(), key=lambda m: m["loss_listener"])
    lines = [r"\begin{tabular}{lrrrr}", r"\toprule",
             r"Model & Speaker & Listener & Change [95\%] & Listener vs within-type mix [95\%] \\", r"\midrule"]
    for m in rows:
        g = m["listener_vs_type_mix"]
        lines.append(f"{m['label']} & {tex(m['loss_speaker'])} & {tex(m['loss_listener'])} & "
                     f"{tex(m['same_day_change'])} [{tex(m['same_day_interval'][0])}, {tex(m['same_day_interval'][1])}] & "
                     f"{tex(g['delta'])} [{tex(g['interval'][0])}, {tex(g['interval'][1])}] \\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(lines)


def main():
    figure_gaps()
    figure_order()
    figure_listener()
    figure_thinking()
    figure_sarcasm()
    figure_noise()
    TABLES.mkdir(exist_ok=True)
    for name, build in (("main", table_main), ("order", table_order), ("bridge", table_bridge), ("listener", table_listener)):
        (TABLES / f"{name}.tex").write_text(build() + "\n", "utf-8")
    print("Wrote", len(list(FIGURES.glob("*.pdf"))), "figures and 4 tables")


if __name__ == "__main__":
    main()
