import re
from collections import Counter
from pathlib import Path
from public_circa import iter_circa, CUES
TSV=str(Path('~/Downloads/circa-data.tsv').expanduser())
with open(TSV,encoding='utf-8-sig',newline='') as s:
    recs=list(iter_circa(s))
idx=[(r,v) for r,v in recs if CUES['i guess'].search(r['answer-Y'])]
print(Counter(' '.join(r['question-X'].lower().split()[:2]) for r,_ in idx).most_common())
# per-row majority by question form
req=re.compile(r"^\s*(would|could|can|will|are you (willing|able|going|free|up for)|do you (want|mind|need)|would you mind|wanna)\b",re.I)
for form in (True,False):
    sel=[v for r,v in idx if bool(req.search(r['question-X']))==form]
    c=Counter(x for v in sel for x in v); n=sum(c.values())
    print('request form' if form else 'other form',len(sel),'rows',{k:round(x/n,2) for k,x in c.most_common(3)})
