"""Aggregate-only: mass on the 'unsure' label in Circa pairs, by model and view; Gemma reply-only loss split."""
import json, re, sys, os, statistics, collections
from pathlib import Path
sys.path.insert(0,'/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench')
from forecast_task import parse, prompt
from study_cases import cases, stamp
import circa_task as ct, grade
print('label 6 is', repr(ct.ORDER[6])[:60], '| label 5', repr(ct.ORDER[5])[:40], '| label 7', repr(ct.ORDER[7])[:20])
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
rows=cases('pairs',os.path.expanduser('~/Downloads/circa-data.tsv'))
tot=[0]*8
for r in rows:
    for i,c in enumerate(r.counts): tot[i]+=c
print('human vote share per label', [round(t/sum(tot),3) for t in tot], 'votes', sum(tot))
for m in ['openai','anthropic','sail','ollama']:
    txt={x['hash']:x['text'] for x in map(json.loads,open(W/'hosted'/f'{m}-pairs-v2.jsonl')) if x['status']==200}
    for v in ['answer','qa','full']:
        mass=[];ge50=0;ge90=0;seen=set()
        for r in rows:
            h=stamp(prompt('pairs',r,v))
            if h in seen: continue
            seen.add(h); s=parse(txt[h],8)
            if s is None: continue
            mass.append(s[6]/100); ge50+=s[6]>=50; ge90+=s[6]>=90
        print(m,v,'valid',len(mass),'mean unsure mass',round(statistics.fmean(mass),3),'answers>=50% unsure',ge50,'>=90%',ge90)
# Gemma reply-only loss split by row
txt={x['hash']:x['text'] for x in map(json.loads,open(W/'hosted'/'ollama-pairs-v2.jsonl')) if x['status']==200}
grp=collections.defaultdict(list)
for r in rows:
    t=txt[stamp(prompt('pairs',r,'answer'))]; s=parse(t,8)
    if s is None:
        m_=re.search(r'\[[^\[\]]*\]',t)
        g='allzero' if m_ else 'prose'
        grp[g+' (charged 2)'].append(2.0)
        grp[g+' if even split'].append(grade.loss([1/8]*8,r.counts))
    else:
        L=grade.loss([x/100 for x in s],r.counts)
        grp['valid unsure>=50' if s[6]>=50 else 'valid other'].append(L)
for k,v in sorted(grp.items()): print('gemma reply-only',k,'rows',len(v),'mean loss',round(statistics.fmean(v),4))
# what the reply-only mean becomes if all-zero is scored as even split
full={x['hash']:x['text'] for x in map(json.loads,open(W/'hosted'/'ollama-pairs-v2.jsonl')) if x['status']==200}
L_even=[];L_pen=[];Lf=[]
for r in rows:
    t=txt[stamp(prompt('pairs',r,'answer'))]; s=parse(t,8)
    f=parse(full[stamp(prompt('pairs',r,'full'))],8); Lf.append(grade.loss([x/100 for x in f],r.counts))
    if s: l=grade.loss([x/100 for x in s],r.counts); L_even.append(l); L_pen.append(l)
    else:
        L_pen.append(2.0)
        L_even.append(grade.loss([1/8]*8,r.counts) if re.search(r'\[[^\[\]]*\]',t) else 2.0)
print('gemma reply-only penalized',round(statistics.fmean(L_pen),4),'allzero-as-even',round(statistics.fmean(L_even),4),'full',round(statistics.fmean(Lf),4))
print('gain penalized',round(statistics.fmean(Lf)-statistics.fmean(L_pen),4),'gain allzero-as-even',round(statistics.fmean(Lf)-statistics.fmean(L_even),4))
