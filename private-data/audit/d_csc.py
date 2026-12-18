import load, grade, csv, os
from statistics import fmean, pstdev
from collections import defaultdict, Counter
import public_csc as csc
import study_cases as sc
rows,out=load.load('csc')
with open(load.CSC,encoding='utf-8-sig',newline='') as f:
    reader=csv.DictReader(f,strict=True)
    raw=list(reader)
# per (writer, context) -> {evaluator: score}
ratings=defaultdict(dict); own={}
for r in raw:
    k=(r['global_speaker'],r['global_context_name']); ratings[k][r['global_evaluator']]=int(r['sarcasm_score_by_evaluator']); own[k]=int(r['sarcasm_score_by_speaker'])
allscores=Counter(s for d in ratings.values() for s in d.values())
n=sum(allscores.values())
print('evaluator score distribution 1..6:',[round(allscores[i]/n,3) for i in range(1,7)], 'share at 3 or 4:',round((allscores[3]+allscores[4])/n,3))
# evaluator leniency: positive rate per evaluator over all their ratings
ev=defaultdict(list)
for k,d in ratings.items():
    for e,s in d.items(): ev[e].append(s>=4)
rates=[fmean(v) for v in ev.values()]
print('evaluators',len(ev),'ratings each ~',round(fmean(len(v) for v in ev.values()),1),
      'positive-rate sd',round(pstdev(rates),3),'share of evaluators <10% positive',round(sum(x<.1 for x in rates)/len(rates),3),'>60%',round(sum(x>.6 for x in rates)/len(rates),3))
# map selected rows back: rebuild selection like study_cases.csc_cases
with open(load.CSC,encoding='utf-8-sig',newline='') as f:
    resp,_=csc.read_groups(f)
by_writer=defaultdict(list)
for r in resp: by_writer[r.writer,r.role].append(r)
sel=[]
for writer in sorted({r.writer for r in resp}):
    for role in csc.ROLES:
        r=min(by_writer[writer,role],key=lambda x: sc.stamp([writer,x.context_id]))
        sel.append(r)
keyof={sc.stamp([r.writer,r.context_id]):r for r in sel}
assert set(keyof)=={r.key for r in rows}
# oracle 1: panel positive rate on the writer's OTHER replies (same four evaluators)
def panel_forecast(r):
    others=[k for k in ratings if k[0]==r.writer and k[1]!=r.context_id]
    v=[s>=4 for k in others for s in ratings[k].values()]
    return fmean(v)
# oracle 2: writer's self-rating >=4 on other replies (writer style), no evaluator info
L_panel=[];L_const=[];L_self=[]
allpos=fmean(r.counts[0]/4 for r in rows)
for row in rows:
    r=keyof[row.key]
    q=panel_forecast(r)
    L_panel.append(grade.loss([q,1-q],row.counts))
    L_const.append(grade.loss([allpos,1-allpos],row.counts))
print(f'selected 256: constant base-rate forecast {fmean(L_const):.3f}; panel positive rate on same writer other replies (no text of scored reply) {fmean(L_panel):.3f}')
for p,ps in out.items():
    f=ps['full']; a=ps['answer']
    print(f"  {load.NAME[p]:20s} full {fmean(grade.loss(f[r.key],r.counts) for r in rows):.3f} reply-only {fmean(grade.loss(a[r.key],r.counts) for r in rows):.3f}")
# blend: model full with panel rate 50/50
for p,ps in out.items():
    f=ps['full']
    L=[grade.loss([(f[r.key][0]+panel_forecast(keyof[r.key]))/2,0],r.counts) for r in rows] if False else None
# writer self vs observers in selected
agree=Counter()
for row in rows:
    r=keyof[row.key]; agree[(r.score>=4, r.high)]+=1
print('selected: (writer>=4, observers>=4 count):',sorted(agree.items()))
