import sys
from study_cases import cases
from forecast_task import prompt
import answer_order as ao
W = "/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work"
paths = {"smoke": sys.argv[1], "pairs": sys.argv[1], "contrast": sys.argv[1], "cei": W + "/cei", "csc": sys.argv[2]}
try:
    from tokenizers import Tokenizer
    tok = Tokenizer.from_file(W + "/gpt2/tokenizer.json")
except Exception as e:
    tok = None; print("no tokenizer", type(e).__name__)
for task, path in paths.items():
    rows = cases(task, path)
    pl = max(len(prompt(task, r, v).encode()) for r in rows for v in r.views)
    ct = max(len(r.choice_text(v, tuple(range(len(r.options)))).encode()) for r in rows for v in r.views)
    line = f"{task}: longest v2 prompt {pl} bytes, longest letter prompt {ct} bytes"
    if tok:
        mt = max(len(tok.encode(r.choice_text(v, tuple(range(len(r.options)))) + "\nAnswer:").ids) for r in rows for v in r.views)
        over = sum(len(tok.encode(r.choice_text(v, tuple(range(len(r.options)))) + "\nAnswer:").ids) > 1024 for r in rows for v in r.views)
        line += f", longest GPT-2 letter prompt {mt} tokens, over 1024: {over}"
    print(line)
