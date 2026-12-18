from collections import Counter, defaultdict
import re,csv,hashlib,json,os,sys,random
from itertools import combinations
from pathlib import Path
from statistics import mean,median
sys.path.insert(0,os.getcwd())
import study_cases as s, local_probe as l, circa_task as t, circa_pairs as p
P=Path.home()/'Downloads'
W=Path(os.environ['W'])
def h(x):
 return hashlib.sha256(json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def norm(x):
 return ' '.join(re.findall(r'\w+',x.casefold()))
def sha(file):
 return hashlib.sha256(file.read_bytes()).hexdigest()
def verify(items):
 print(len(items),len(set(x.unit for x in items)),sum(sum(x.counts) for x in items),Counter(x.group for x in items))
 for v in items[0].views:
  print('unique '+v, len(set(x.choice_text(v,tuple(range(len(x.options)))) for x in items)))
  for x in items:
   n=len(x.options)
   orders=(tuple(range(n)),tuple(reversed(range(n))))
   assert l.permutations(n)==orders
   for order in orders:
    assert l.unpermute([x.counts[i] for i in order],order)==list(x.counts)
    assert json.loads(x.choice_text(v,order).split('\n\n')[1])==x.views[v]
 print('all agree',sum(max(x.counts)==sum(x.counts) for x in items),
       'vote frequencies',list(map(sum,zip(*(r.counts for r in items)))),
       'empirical-votes loss',mean(1-sum((n/sum(x.counts))**2 for n in x.counts) for x in items))
def info(rows):
 r={x['id']:x for x in rows}
 g=defaultdict(set)
 c=defaultdict(set)
 for i,x in r.items():
  q,z=norm(x['question-X']),norm(x['canquestion-X'])
  if q and z:
   g[q].add(z);g[z].add(q)
  c[x['context'],x['question-X']].add(i)
 clusters={}
 for x in rows:
  k=norm(x['question-X'])
  if k in clusters:continue
  seen={k}; stack=[k]
  while stack:
   for v in g[stack.pop()]-seen: stack.append(v);seen.add(v)
  for z in seen:clusters[z]=min(seen)
 print('Question components',len(set(clusters.values())))
 smoke=[]
 for context in sorted(set(x['context'] for x in rows)):
  k=min((k for k,ids in c.items() if k[0]==context and len(ids)==10),key=h)
  smoke.extend(sorted(c[k]))
 print('Smoke hash',hashlib.sha256(''.join('circa-'+i+'\n'for i in smoke).encode()).hexdigest())
 key={i:clusters[norm(x['question-X'])] for i,x in r.items()}
 ans={i:norm(x['answer-Y']) for i,x in r.items()}
 block={key[i] for i in smoke}; banned={ans[i] for i in smoke}
 groups=defaultdict(list)
 for i,x in r.items():groups[x['context'],x['answer-Y']].append(i)
 groups={k:v for k,v in groups.items() if len({r[i]['question-X'] for i in v})>=2}
 print('raw groups',len(groups),'raw rows',sum(map(len,groups.values())))
 pools=defaultdict(list)
 for (a,b),ids in groups.items():
  for i,j in combinations(sorted(ids),2):
   if key[i]!=key[j] and ans[i]: pools[a].append((h([a,b,i,j]),i,j))
 for v in pools.values():v.sort(reverse=True)
 selected=[]
 for it in range(10):
  for context in sorted(pools):
   while True:
    _,i,j=pools[context].pop()
    if key[i] in block or key[j] in block or ans[i] in banned:continue
    block.update((key[i],key[j]));banned.add(ans[i]);selected.extend((i,j));break
 print('Pair hash',hashlib.sha256(''.join('circa-'+i+'\n' for i in selected).encode()).hexdigest())
 print('Overlap ids, clusters, replies',*[len({x[i] for i in smoke}&{x[i] for i in selected}) for x in [{k:k for k in r},key,ans]])
 print('Repeated answers full-data frequencies',Counter(len(groups[r[i]['context'],r[i]['answer-Y']]) for i in selected[::2]))
 print('median full and pair answer word count',median(len(v.split()) for v in ans.values()),median(len(ans[i].split()) for i in selected))
 print('Short answers, overall vs pairs',mean(len(v.split())<=3 for v in ans.values()),mean(len(ans[i].split())<=3 for i in selected))
 print('Mean lengths',mean(len(v.split()) for v in ans.values()),mean(len(ans[i].split()) for i in selected))
 print('cue hits',Counter(v for i in selected for v in ['whatever','i guess','maybe'] if re.search(r'\b'+v+r'\b',ans[i])))
 assert len({key[k] for k in selected})==200 and len({ans[k] for k in selected})==100
 random.Random(43).shuffle(rows)
 assert [(rows[i]['id'],rows[j]['id']) for i,j in p.choose(rows,set(smoke))]==list(zip(selected[::2],selected[1::2]))
 return [r[i] for i in smoke],[r[i] for i in selected]
def verify_circa():
 path=P/'circa-data.tsv'
 print(sha(path))
 raw=list(csv.DictReader(path.open(encoding='utf-8-sig'),delimiter='\t'))
 a,b=info(raw)
 print('circa')
 for name,ori in [('smoke',a),('pairs',b)]:
  items=s.cases(name,path); verify(items)
  for x,r in zip(items,ori):
   assert x.key=='circa-'+r['id']
   assert x.views['full']==dict(context=r["context"],X=r['question-X'],Y=r['answer-Y'])
   assert x.views['qa']==dict(X=r['question-X'],Y=r['answer-Y'])
   assert x.views['answer']==dict(Y=r['answer-Y'])
  if name=='pairs':
   def majority(y): return y.index(max(y)) if max(y)>=3 else None
   arr=list(zip(items[::2],items[1::2]))
   for a,b in arr:
    assert a.views['answer']==b.views['answer'] and a.views['qa']!=b.views['qa'] and a.views['full']['context']==b.views['full']['context'] and a.unit==b.unit
   print('Pair shift',Counter('unclear' if None in (ma,mb) else 'same' if ma==mb else 'opposite binary' if {ma,mb}=={0,1} else 'other change' for a,b in arr for ma,mb in [(majority(a.counts),majority(b.counts))]))
   print('Counts tied,TV',Counter(sum(abs(x-y) for x,y in zip(a.counts,b.counts)) /10 for a,b in arr))
   print('Pair drop bound empirical',mean(sum(((x-y)/5)**2 for x,y in zip(a.counts,b.counts))/4 for a,b in arr))
   print('Per setting',Counter(a.group for a,b in arr if {majority(a.counts),majority(b.counts)}=={0,1}))
 print('passes')
def cei():
 path=W/'cei'
 items=s.cases('cei',path);verify(items)
 labels=set(s.EMOTIONS)
 print('cei')
 allvals=[]
 attr=set()
 for f in sorted(path.glob('*.csv')):
  rows=list(csv.DictReader(f.open(encoding='utf-8-sig')))
  head=[k for k in rows[0] if k.startswith('sl_plutchik_primary_')]
  attr.update(head)
  panel=[Counter(x[h] for h in head) for x in rows]
  allvals.extend(panel)
  print(f.name,sha(f),'votes',Counter(len(y) for y in panel),
    'gold disagrees w majority when known',sum(len(z)<3 and z[x['gold_standard']]<2 for x,z in zip(rows,panel)),
    'gold outside split',sum(len(z)==3 and z[x['gold_standard']]==0 for x,z in zip(rows,panel)),
    'quotes label',sum(any(re.search(r'\b'+lab+r'\b',x['sd_situation'].lower())for lab in labels) for x in rows))
  for x,z in zip(rows,panel):
   key=h([f.stem.split('_',1)[1],x['id']])
   y=next(item for item in items if item.key==key)
   assert y.counts==tuple(z[k] for k in s.EMOTIONS)
   assert y.views['full']=={k:x['sd_'+k] for k in ['situation','speaker_role','listener_role','utterance']}
   assert y.views['answer']=={'utterance':x['sd_utterance']}
 print('unanimous/2/3',Counter(len(z) for z in allvals),'unique annotators',len(attr))
 p=mean(sum(y*(y-1) for y in x.values())/6 for x in allvals)
 q=sum((n/900)**2 for n in sum(allvals,Counter()).values())
 print('Kappa', (p-q)/(1-q))
def csc():
 path=P/'data_part2.csv';print('CSC',sha(path))
 items=s.cases('csc',path);verify(items)
 groups=defaultdict(list)
 raw=defaultdict(set)
 for x in csv.DictReader(path.open(encoding='utf-8-sig')):
  key=x['global_speaker'],x['global_context_name'];groups[key].append(x);raw[key[0],x['interlocutor_relationship']].add(key)
 bygo=defaultdict(set)
 for k,v in raw.items():
  pair=min(v,key=h)
  row=groups[pair]
  x=row[0]
  it=next(x for x in items if x.key==h(pair))
  n=sum(int(r['sarcasm_score_by_evaluator'])>=4 for r in row)
  assert it.counts==(n,4-n)
  assert it.views['full']==dict(relationship=x['interlocutor_relationship'].replace('_',' '),situation=x['context_text'],reply=x['response_text']) and it.views['answer']==dict(reply=x['response_text'])
  bygo[it.group].add(x['context_text'])
 print('Distinct context texts',len(set.union(*bygo.values())),len(set.intersection(*bygo.values())))
 print('Tied',sum(x.counts[0]==2 for x in items))
 print('by role',[(grp,Counter(x.counts[0] for x in items if x.group==grp))for grp in bygo])
verify_circa();cei();csc()
