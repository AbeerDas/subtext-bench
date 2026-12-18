import load, re, os
from statistics import fmean, median
from collections import Counter
import public_circa as pc
rows_all=[]
with open(load.TSV,encoding='utf-8-sig',newline='') as s:
    for row,votes in pc.iter_circa(s): rows_all.append((row,votes))
ctx=Counter(r['context'] for r,_ in rows_all)
print('Circa rows',len(rows_all),'distinct context strings',len(ctx),'mean context words',round(fmean(len(c.split()) for c in ctx),1))
allv=Counter(v for _,vs in rows_all for v in vs); n=sum(allv.values())
print('all Circa vote shares',{k:round(v/n,3) for k,v in allv.most_common()})
tok=lambda t: re.findall(r"[a-z']+",t.lower())
POL=re.compile(r"\b(yes|yeah|yep|yup|no|nope|nah|not|never|sure|definitely|absolutely|of course|n't)\b|n't",re.I)
def stats(texts,label):
    L=[len(tok(t)) for t in texts]
    print(f'  {label}: n={len(texts)} median words {median(L)} share with explicit polarity word {fmean(bool(POL.search(t)) for t in texts):.2f}')
stats([r['answer-Y'] for r,_ in rows_all],'all Circa replies')
for task in ['pairs','contrast']:
    rows,_=load.load(task)
    stats([r.views['full']['Y'] for r in rows],task+' replies')
    print('  ',task,'distinct settings',len({r.views['full']['context'] for r in rows}),'pairs with identical setting and reply but different question:',
          sum(1 for u in {r.unit for r in rows} if len({(x.views['full']['context'],x.views['full']['Y']) for x in rows if x.unit==u})==1))
# motivating phrases in all Circa
for cue in ['i guess','whatever']:
    sel=[vs for r,vs in rows_all if re.search(r'\b'+cue+r'\b',r['answer-Y'],re.I)]
    c=Counter(v for vs in sel for v in vs); m=sum(c.values())
    print(f'replies containing "{cue}": {len(sel)} rows, vote shares',{k:round(v/m,2) for k,v in c.most_common()})
