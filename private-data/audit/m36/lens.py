import statistics, os, sys
from pathlib import Path
import contrast, circa_task as ct, circa_pairs as cp
from circa_baseline import tokenize
from public_circa import iter_circa
from study_cases import CIRCA_SHA, check
p=Path(os.path.expanduser("~/Downloads/circa-data.tsv"))
with p.open(encoding="utf-8-sig", newline="") as s:
    rows, panels = zip(*iter_circa(s))
excluded = {x.case_id.removeprefix("circa-") for split in ("smoke","pairs") for x in ct.load_items(p, split)}
sel = contrast.select(rows, panels, excluded)
def L(i): return len(tokenize(rows[i]["answer-Y"]).split()) if isinstance(tokenize(rows[i]["answer-Y"]),str) else len(tokenize(rows[i]["answer-Y"]))
sh=[L(i) for g,i,j in sel if g=="shift"]; st=[L(i) for g,i,j in sel if g=="stable"]
allL=[L(i) for i in range(len(rows))]
print("shift pairs",len(sh),"reply tokens median",statistics.median(sh),"mean",round(statistics.mean(sh),2),"max",max(sh))
print("stable pairs",len(st),"median",statistics.median(st),"mean",round(statistics.mean(st),2))
print("all circa replies median",statistics.median(allL),"mean",round(statistics.mean(allL),2))
print("tokenize type",type(tokenize("a b")))
from collections import Counter
c=Counter(); rowsWithHedge=0
for g,i,j in sel:
    for idx in (i,j):
        held=[panels[idx][k] for k in contrast.vote_order(rows[idx]["id"])[2:]]
        c.update(held)
        if any(v not in ("Yes","No") for v in held): rowsWithHedge+=1
print("held-out vote labels",dict(c)); print("rows with any non yes/no held vote",rowsWithHedge,"of",2*len(sel))
