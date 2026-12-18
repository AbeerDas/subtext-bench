import sys
from pathlib import Path
REPO = Path("/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench")
WORK = REPO.parent.parent / "work"
sys.path.insert(0, str(REPO))
import study_cases as sc
from local_probe import permutations
SRC = {"smoke": Path.home()/"Downloads/circa-data.tsv", "pairs": Path.home()/"Downloads/circa-data.tsv", "cei": WORK/"cei", "csc": Path.home()/"Downloads/data_part2.csv"}
try:
    from tokenizers import Tokenizer
    tok = Tokenizer.from_file(str(WORK/"gpt2/tokenizer.json"))
except Exception as e:
    tok = None; print("no tokenizers lib:", type(e).__name__)
for t, p in SRC.items():
    rows = sc.cases(t, p)
    lens, toks = [], []
    for r in rows:
        for v in r.views:
            for o in permutations(len(r.options)):
                s = r.choice_text(v, o) + "\nAnswer:"
                lens.append(len(s.encode()))
                if tok: toks.append(len(tok.encode(s).ids))
    print(t, "max bytes", max(lens), "mean bytes", round(sum(lens)/len(lens)), ("max gpt2 tokens %d, over 1024: %d" % (max(toks), sum(x > 1024 for x in toks))) if tok else "")
