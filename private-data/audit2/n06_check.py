"""Aggregate-only check of the repeat-and-reversed subset against the main battery plans."""
import os
from pathlib import Path

import order_subset as o
from external import build_plan
from study_cases import cases

W = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work"
TSV = str(Path.home() / "Downloads/circa-data.tsv")
CSC = str(Path.home() / "Downloads/data_part2.csv")
SOURCES = dict(pairs=TSV, contrast=TSV, cei=W + "/cei", csc=CSC)

total = 0
for task, src in SOURCES.items():
    rows = cases(task, src)
    picked = o.subset(task, rows)
    total += len(picked)
    main, size = build_plan(task, src)
    rep = o.plan(task, rows, "repeat")
    rev = o.plan(task, rows, "reverse")
    print(task, "rows", len(rows), "picked", len(picked),
          "| main prompts", len(main),
          "| repeat", len(rep), "in main", len(set(rep) & set(main)),
          "| reverse", len(rev), "in main", len(set(rev) & set(main)),
          "| repeat&reverse", len(set(rep) & set(rev)),
          "| main not in repeat", len(set(main) - set(rep)))
print("total picked rows", total)
