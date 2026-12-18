"""Aggregate-only checks for M26. Prints counts and means, never item text."""
import json, re, sys, os, statistics, collections
from pathlib import Path
sys.path.insert(0,'/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench')
from forecast_task import parse, prompt
from study_cases import cases, stamp
import circa_task as ct
import grade
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
SRC=dict(cei=W/'cei',pairs=os.path.expanduser('~/Downloads/circa-data.tsv'),csc=os.path.expanduser('~/Downloads/data_part2.csv'),contrast=os.path.expanduser('~/Downloads/circa-data.tsv'))
VIEWS=dict(cei=['answer','full'],pairs=['answer','qa','full'],csc=['answer','full'],contrast=['full'])
def load(m,task):
    return {r['hash']:r for r in map(json.loads,open(W/'hosted'/f'{m}-{task}-v2.jsonl'))}
def kind(t):
    m=re.search(r'\[[^\[\]]*\]',t or '')
    if not m: return 'prose'
    try: a=json.loads(m.group(0))
    except Exception: return 'badarray'
    if isinstance(a,list) and a and all(isinstance(x,(int,float)) for x in a) and sum(a)==0: return 'allzero'
    return 'other-invalid'
for task in ['pairs','cei','csc','contrast']:
    rows=cases(task,SRC[task]); n=len(rows[0].options)
    for m in ['openai','anthropic','sail','ollama']:
        rec=load(m,task)
        for v in VIEWS[task]:
            seen={};
            for r in rows:
                h=stamp(prompt(task,r,v)); seen.setdefault(h,r)
            c=collections.Counter(); maxp=[]; top=collections.Counter(); status=collections.Counter()
            for h in seen:
                x=rec.get(h)
                if x is None: c['missing']+=1; continue
                status[x['status']]+=1
                if x['status']!=200: c['non200']+=1; continue
                s=parse(x['text'],n)
                if s is None: c[kind(x['text'])]+=1
                else:
                    maxp.append(max(s)/100); top[s.index(max(s))]+=1
            print(task,m,v,'distinct',len(seen),dict(c),'meanmax',round(statistics.fmean(maxp),3) if maxp else None,
                  ('top label counts '+str(sorted(top.items()))) if task=='pairs' else '')
