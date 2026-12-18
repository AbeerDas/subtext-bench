"""Aggregate-only: request phrasings the audit2 REQUEST_Q pattern misses, and ability questions it catches. Counts only."""
import re
import sys
from collections import Counter
sys.dont_write_bytecode = True
sys.path.insert(0, "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
sys.path.insert(0, "/private/tmp/claude-501/-Users-abeerdas-Library-Application-Support-Claude-scratch-workspaces-afa169ef-8d36-4013-8431-09abc8838324-8e28150f-a97d-4e17-bc97-b6796ab50916-scratch-2026-12-18-14eb70/c970d713-2d35-450b-acab-da1d4d13a7af/scratchpad/audit2")
import study_cases as sc
from coverage import REQUEST_Q, INVITE_Q
TSV = "/Users/abeerdas/Downloads/circa-data.tsv"
MISSED = re.compile(r"^\s*(do you mind|could i|can i (have|use|come|stay|crash|bring|join)|is it possible|would it be possible|are you able to|will you be able|would you be able|could you possibly|can we|could we|would you be willing|are you willing)\b", re.I)
ABILITY = re.compile(r"^\s*(can|could) you (cook|speak|play|swim|drive|read|sing|dance|ski|code|program)\b", re.I)
for task in ("pairs", "contrast"):
    cases = sc.cases(task, TSV)
    m = sum(1 for c in cases if MISSED.search(c.views["full"]["X"]) and not REQUEST_Q.search(c.views["full"]["X"]) and not INVITE_Q.search(c.views["full"]["X"]))
    a = sum(1 for c in cases if ABILITY.search(c.views["full"]["X"]))
    print(task, "extra request-like phrasings missed", m, "ability questions caught", a)
