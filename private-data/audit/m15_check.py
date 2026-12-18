import re, sys
from collections import Counter
from pathlib import Path
import study_cases as sc, circa_task as ct
from public_circa import iter_circa
TSV=str(Path('~/Downloads/circa-data.tsv').expanduser())
cue=re.compile(r'\bi\s+guess\b',re.I)
# all Circa rows with the cue
with open(TSV,encoding='utf-8-sig',newline='') as s:
    recs=list(iter_circa(s))
hits={r['id'].strip() for r,_ in recs if cue.search(r['answer-Y'])}
print('Circa rows with "i guess" in answer:',len(hits))
for task in ['smoke','pairs','contrast']:
    rows=sc.cases(task,TSV)
    ids={r.key.removeprefix('circa-') for r in rows}
    print(task,'cases',len(rows),'containing i guess:',len(ids&hits))
