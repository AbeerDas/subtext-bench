import json, sys, statistics, collections
from pathlib import Path
sys.path.insert(0,'/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench')
from forecast_task import parse, prompt
from study_cases import cases, stamp, EMOTIONS
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
rows=cases('cei',W/'cei')
def load(m):
    f=W/'round2'/f'{m}-cei.jsonl' if m in('astra','opus') else W/'hosted'/f'{m}-cei-v2.jsonl'
    return {r['hash']:r for r in map(json.loads,open(f)) if r['status']==200}
def corr(x,y):
    mx,my=statistics.fmean(x),statistics.fmean(y)
    sx=sum((a-mx)**2 for a in x)**.5; sy=sum((b-my)**2 for b in y)**.5
    return sum((a-mx)*(b-my) for a,b in zip(x,y))/(sx*sy)
for m,nm in [('sail','DeepSeek'),('ollama','Gemma'),('opus','Opus'),('astra','Astra'),('anthropic','Haiku'),('openai','GPT-4.1 mini')]:
    recs=load(m); fs=[]
    for r in rows:
        rec=recs.get(stamp(prompt('cei',r,'full'))); v=parse(rec['text'],8) if rec else None
        if v: fs.append((r,v))
    firstmax=sum(v.index(max(v)) in (0,7) for _,v in fs)/len(fs)
    bygrp=collections.defaultdict(list)
    for r,v in fs: bygrp[r.group].append(v[7]/100)
    ct=corr([v[7] for _,v in fs],[r.counts[7] for r,_ in fs]); ca=corr([v[0] for _,v in fs],[r.counts[0] for r,_ in fs])
    print(f"{nm:13s} first-max in anger/trust {firstmax:.3f}  trust mass by subtype",{g[:8]:round(statistics.fmean(x),2) for g,x in sorted(bygrp.items())},f"corr(trust mass, reader trust votes) {ct:.2f} corr(anger) {ca:.2f}")
