"""Aggregate-only recheck of M23: CEI first/last label mass and top choices."""
import json, sys, statistics, collections
from pathlib import Path
REPO='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench'
sys.path.insert(0,REPO)
from forecast_task import parse, prompt
from study_cases import cases, stamp, EMOTIONS
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
rows=cases('cei',W/'cei'); n=8
print('scenarios',len(rows),'labels',EMOTIONS)
def load(m):
    f=W/'round2'/f'{m}-cei.jsonl' if m in('astra','opus') else W/'hosted'/f'{m}-cei-v2.jsonl'
    return {r['hash']:r for r in map(json.loads,open(f)) if r['status']==200}
# readers
tot=sum(sum(r.counts) for r in rows)
hv=[sum(r.counts[j] for r in rows)/tot for j in range(n)]
print('reader vote share',dict(zip(EMOTIONS,[round(x,3) for x in hv])),'first+last',round(hv[0]+hv[-1],3))
uniq=collections.Counter(); nouniq=0; unanim=collections.Counter()
for r in rows:
    mx=max(r.counts)
    if list(r.counts).count(mx)==1: uniq[EMOTIONS[r.counts.index(mx)]]+=1
    else: nouniq+=1
    if mx==sum(r.counts): unanim[EMOTIONS[r.counts.index(mx)]]+=1
print('reader unique plurality',dict(uniq),'none',nouniq,'anger+trust',uniq['anger']+uniq['trust'],'of',len(rows),'=',round((uniq['anger']+uniq['trust'])/len(rows),3),'; of clear',round((uniq['anger']+uniq['trust'])/sum(uniq.values()),3))
print('unanimous',sum(unanim.values()),dict(unanim))
names=dict(openai='GPT-4.1 mini',anthropic='Haiku',sail='DeepSeek',ollama='Gemma',astra='Astra',opus='Opus')
for m in ['sail','ollama','opus','astra','anthropic','openai']:
    recs=load(m); fs=[]
    for r in rows:
        rec=recs.get(stamp(prompt('cei',r,'full')))
        v=parse(rec['text'],n) if rec else None
        if v: fs.append((r,v))
    V=[v for _,v in fs]
    mass=[statistics.fmean(v[j] for v in V)/100 for j in range(n)]
    uniqtop=[EMOTIONS[v.index(max(v))] for v in V if v.count(max(v))==1]
    tie=sum(v.count(max(v))>1 for v in V)
    # any-top: anger or trust among the maxima
    anytop=sum(any(v[j]==max(v) for j in (0,7)) for v in V)
    ut=collections.Counter(uniqtop)
    # unanimous scenarios: model unique top trust
    un=[(r,v) for r,v in fs if max(r.counts)==sum(r.counts)]
    un_trust=sum(v.index(max(v))==7 and v.count(max(v))==1 for r,v in un)
    un_trust_correct=sum(v.index(max(v))==7 and v.count(max(v))==1 and r.counts[7]==3 for r,v in un)
    print(f"{names[m]:13s} valid {len(V)} first+last {mass[0]+mass[7]:.3f} anger {mass[0]:.3f} trust {mass[7]:.3f} | uniq-top anger {ut['anger']} trust {ut['trust']} -> {(ut['anger']+ut['trust'])/len(V):.3f} of valid; ties {tie}; anger/trust among maxima {anytop/len(V):.3f} | unanimous valid {len(un)} uniq-top trust {un_trust} (readers trust {un_trust_correct})")
    print('    mass',[round(x,3) for x in mass])
