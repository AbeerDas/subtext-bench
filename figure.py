"""Recreate the confirmed-pair figure locally from aggregate counts (Matplotlib)."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

SYSTEMS = (("openai","GPT-4.1 mini"), ("anthropic","Claude Haiku 4.5"),
           ("sail","DeepSeek V4.1 Flash"), ("ollama","Gemma 4 31B"))


def draw(destination):
    report = json.loads(Path(__file__).with_name("results").joinpath("pilot.json").read_text())
    scores = report["tasks"]["contrast"]["direct"]
    ink, subtle, paper = "#132E2D", "#415F5D", "#FAF9F4"
    teal, orange = "#006F62", "#AC4827"
    fig = plt.figure(figsize=(10,5.35), facecolor=paper)
    ax = fig.add_axes([.255, .215, .685, .488], facecolor=paper)
    fig.text(.04,.91,"When the same reply changes meaning",fontfamily="DejaVu Serif",
             fontsize=22,color=ink)
    fig.text(.04,.843,"Share of pairs where both top choices matched the readers’ majorities",
             fontsize=12.5,color=subtle)
    for x,label,color,marker in [(.055,"Yes/no reversal  ·  46 pairs",orange,"o"),
                                 (.487,"Stable majority  ·  49 pairs",teal,"D")]:
        ax.plot([x],[.766],transform=fig.transFigure,clip_on=False,
                marker=marker,color=color,ls="",ms=8)
        fig.text(x+.02,.755,label,fontsize=11.5,color=color,fontweight="bold")
    ax.set_xlim(0,1)
    ax.set_ylim(-.6,3.6)
    ax.set_xticks([0,.25,.5,.75,1])
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=1,decimals=0))
    ax.set_yticks([3,2,1,0],[s[1] for s in SYSTEMS])
    ax.tick_params(axis="x",colors=subtle,length=0,labelsize=11,pad=7)
    ax.tick_params(axis="y",colors=ink,length=0,labelsize=12,pad=14)
    ax.grid(axis="x",color="#D7DEDA",lw=.9)
    for spine in ax.spines.values():
        spine.set_visible(False)
    for (key,_), y in zip(SYSTEMS,[3,2,1,0]):
        d=scores[key]["by_screen"]
        a=d["shift"]["both_reversed"]
        b=d["stable"]["both_stable"]
        x1,x2=a/46,b/49
        ax.plot([x1,x2],[y,y],color="#A8BDB5",lw=2.2,zorder=2)
        for x,color,mark,value,align,offset in [(x1,orange,"o",f"{a}/46","right",-11),
                                                (x2,teal,"D",f"{b}/49","left",11)]:
            ax.plot(x,y,marker=mark,color=color,ms=9,zorder=3)
            ax.annotate(value,(x,y),xytext=(offset,0),textcoords='offset points',
                        ha=align,va='center',fontsize=11.5,color=color,fontweight='bold',
                        bbox=dict(facecolor=paper,edgecolor="none",pad=.8))
    fig.text(.04,.073,"Circa challenge  •  Selected using two votes per text and scored on three others.",
             fontsize=10.5,color=subtle)
    fig.text(.04,.031,"Ties and one invalid Gemma forecast count as misses. These groups were selected for contrast.",
             fontsize=10,color=subtle)
    fig.savefig(destination,dpi=165,facecolor=paper)
    plt.close(fig)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output",type=Path)
    draw(cli.parse_args().output)
