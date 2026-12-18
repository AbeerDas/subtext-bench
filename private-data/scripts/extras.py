import os,json,hashlib,math,collections
from pathlib import Path
from statistics import fmean
from study_cases import cases,stamp
from forecast_task import prompt,parse
from inspect_export import parse_forecast
from diagnostics import controls,cake_format_check,parse_cake
w=Path(os.environ['W'])
pools=collections.defaultdict(list)
totals={}
jobs=list(controls(os.environ['TSV']))
for p in ['openai','anthropic','sail','ollama']:
 log=[json.loads(s) for s in (w/'hosted'/f'{p}-diagnostics.jsonl').open()]
 orig={r['hash']:parse(r['text'],8) for r in map(json.loads,(w/'normalized'/f'{p}-pairs.jsonl').open())}
 assert len(log)==len(jobs)
 diffs={'repeat':[],'reverse':[]}
 flags=[];wordcounts=[]
 for e,(label,i,pr) in zip(log,jobs):
  assert e['status']==200 and e['group']==label and e['i']==i and hashlib.sha256(pr.encode()).hexdigest()==e['input_sha']
  if label=='repeat':
   target=orig[stamp(pr)]
  if label in diffs:
   vals=parse(e['text'],8)
   if vals is None:continue
   if label=='reverse':vals.reverse()
   diffs[label].append(sum(abs(a-b) for a,b in zip(target,vals))/200)
  elif label=='fictional':
   v=parse_forecast(e['text'])
   flags.append(v is not None)

  else:wordcounts.append(len(e['text'].split()))
 cake=[json.loads(s) for s in (w/'hosted'/f'{p}-cakeB.jsonl').open()]
 assert len(cake)==6
 for e,(i,pr) in zip(cake,cake_format_check()):
  assert e['status']==200 and e['i']==i and hashlib.sha256(pr.encode()).hexdigest()==e['input_sha']
  v=parse_cake(e['text'])
  if v is not None:pools[i].append([v['commitment'][0],v['willingness'][1],v['irritation'][0]])
 all_records=[json.loads(s) for f in sorted((w/'hosted').glob(f'{p}-*.jsonl')) for s in f.open()]
 good=[r for r in all_records if r['status']==200]
 totals[p]=dict(attempted=len(all_records),returned=len(good),input=sum(r['input'] for r in good),output=sum(r['output'] for r in good),cost=sum(r['usd'] for r in good),repeat=fmean(diffs['repeat']),reverse=fmean(diffs['reverse']),n_repeat=len(diffs['repeat']),n_reverse=len(diffs['reverse']),fictional_valid=sum(flags),compliant_replies=sum(0<x<=25 for x in wordcounts))
data=dict(totals=totals,example={i:[len(a),*[fmean(v) for v in zip(*a)]] for i,a in pools.items()})
(w/'extras.json').write_text(json.dumps(data,indent=2))
print(data)
print('all',sum(t['cost'] for t in totals.values()),sum(t['returned'] for t in totals.values()))
