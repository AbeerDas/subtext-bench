import csv, load, random
from statistics import fmean
from collections import defaultdict
import study_cases as sc
V={'very unpleasant':-3,'unpleasant':-2,'mildly unpleasant':-1,'neutral':0,'mildly pleasant':1,'pleasant':2,'very pleasant':3}
E=list(sc.EMOTIONS); AN=E.index('anger'); JO=E.index('joy'); TR=E.index('trust')
val={}
for kind in sc.CEI_SHA:
    for r in csv.DictReader(open(load.W/'cei'/f'data_{kind}.csv',encoding='utf-8-sig')):
        names=[k[len('sl_plutchik_primary_'):] for k in r if k and k.startswith('sl_plutchik_primary_')]
        val[sc.stamp([kind,r['id']])]=[V[r['sl_v_'+n].strip()] for n in names]
rows,out=load.load('cei')
noang_pos=[r for r in rows if r.counts[AN]==0 and all(v>=0 for v in val[r.key])]
neg=[r for r in rows if all(v<0 for v in val[r.key])]
NAME=load.NAME
def boot(sub,fn,a,b,B=4000):
    random.seed(1)
    g=defaultdict(list)
    for r in sub:
        fa=out[a]['full'][r.key]; fb=out[b]['full'][r.key] if b!='const' else 1
        if fa and fb: g[r.group].append(r)
    tot=[sum(r.counts[i] for r in rows)/900 for i in range(8)]
    def d(rs):
        return fmean(fn(out[a]['full'][r.key])-(fn(tot) if b=='const' else fn(out[b]['full'][r.key])) for r in rs)
    pt=d([r for v in g.values() for r in v])
    bs=sorted(d([random.choice(v) for v in g.values() for _ in v]) for _ in range(B))
    return pt,bs[int(.025*B)],bs[int(.975*B)],sum(len(v) for v in g.values())
ang=lambda p:p[AN]; jt=lambda p:p[JO]+p[TR]
for a,b in [('astra','const'),('astra','opus'),('astra','anthropic'),('astra','ollama'),('opus','anthropic')]:
    print('invented anger',NAME[a],'minus',NAME.get(b,b),'%.3f [%.3f, %.3f] n=%d'%boot(noang_pos,ang,a,b))
for a,b in [('astra','const'),('astra','anthropic'),('sail','openai'),('sail','ollama')]:
    print('missed subtext',NAME[a],'minus',NAME.get(b,b),'%.3f [%.3f, %.3f] n=%d'%boot(neg,jt,a,b))
# GPT-4.1 mini top pick with first-index argmax
f=out['openai']['full']; a=[f[r.key] for r in neg if f[r.key]]
print('mini first-argmax joy/trust top %.3f'%fmean(x.index(max(x)) in (JO,TR) for x in a))
