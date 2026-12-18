import json,sys,random
from collections import Counter
from statistics import fmean
R='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench'
sys.path.insert(0,R)
from pathlib import Path
from forecast_task import prompt
from study_cases import cases, stamp
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
rows=cases('cei',W/'cei'); by={stamp(prompt('cei',r,'full')):r for r in rows}
opus=[json.loads(l) for l in open(W/'round2/opus-cei.jsonl')]
th=[by[r['hash']] for r in opus if r['output']>40]
tot=Counter(r.group for r in rows); obs=Counter(r.group for r in th)
print('subtype totals',dict(tot)); 
exp={g:len(th)*tot[g]/len(rows) for g in tot}
chi=sum((obs[g]-exp[g])**2/exp[g] for g in tot); print('chi2 %.2f df %d'%(chi,len(tot)-1))
# permutation p for chi2
random.seed(1); allg=[r.group for r in rows]; c=0;N=20000
for _ in range(N):
    s=Counter(random.sample(allg,len(th))); c+= sum((s[g]-exp[g])**2/exp[g] for g in tot)>=chi
print('perm p chi2 %.4f'%(c/N))
# agreement perm
m=[max(r.counts) for r in rows]; thm=[max(r.counts) for r in th]; o=fmean(m)-0  
d=fmean(thm)-fmean([max(by[r['hash']].counts) for r in opus if r['output']<=40]); c=0
idx=list(range(len(rows)))
for _ in range(N):
    random.shuffle(idx); a=[m[i] for i in idx[:36]]; b=[m[i] for i in idx[36:]]
    c+= fmean(a)-fmean(b)<=d
print('agreement diff %.3f one-sided perm p %.3f'%(d,c/N))
# hidden tokens estimate: excess over 19 on long items
long=[r for r in opus if r['output']>40]
print('opus excess over 19 tokens on long items: total',sum(r['output']-19 for r in long),'of all output',sum(r['output'] for r in opus),'share %.2f'%(sum(r['output']-19 for r in long)/sum(r['output'] for r in opus)))
print('opus mean output %.1f median %s'%(fmean(r['output'] for r in opus),sorted(r['output'] for r in opus)[150]))
