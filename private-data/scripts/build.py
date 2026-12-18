"""Read-only validation of saved attempts. Produce private normalized imports and aggregate results."""
from pathlib import Path
from collections import Counter
from itertools import combinations
import json, os, sys, time, hashlib, statistics
import grade, external, study_cases as sc
from forecast_task import plan,parse
from grade import fmean
W=Path(os.environ['W'])
os.umask(0o077)
sources=dict(smoke=os.environ['TSV'],pairs=os.environ['TSV'],cei=W/'cei',csc=os.environ['CSC'], contrast=os.environ['TSV'])
providers=['openai','anthropic','sail','ollama']
viewspec=dict(smoke=['full'],pairs=['answer','qa','full'],cei=['answer','full'],csc=['answer','full'],contrast=['full'])
def compact(obj):
 if isinstance(obj,float):return round(obj,7)
 if isinstance(obj,dict):return {k:compact(v) for k,v in obj.items()}
 if isinstance(obj,list):return [compact(v) for v in obj]
 return obj
def export(r):
 (W/'results.tmp').write_text(json.dumps(compact(r),indent=2,allow_nan=False))
 os.replace(W/'results.tmp',W/'results.json')
def metrics(log):
 good=[r for r in log if r['status']==200]
 resolved=set(r['resolved'] for r in good)
 assert len(resolved)==1, resolved
 return dict(model=next(iter(resolved)),returned=len(good),failed=len(log)-len(good),
  input=sum(r['input'] for r in good),output=sum(r['output'] for r in good),usd=sum(r['usd'] for r in good),
  stops=dict(Counter(r['finish'] for r in good)))
def direct(rows,task,p,inputs):
 file=W/'hosted'/f'{p}-{task}-v2.jsonl'
 log=[json.loads(line) for line in file.open()]
 if sum(r['status']==200 for r in log)<len(inputs):return None
 valid=[]
 for r in log:
  assert r['provider']==p and r['hash'] in inputs
  assert r['input_sha']==hashlib.sha256(inputs[r['hash']].encode()).hexdigest()
  if r['status']==200:valid.append(dict(hash=r['hash'],text=r['text']))
 path=W/'normalized'/f'{p}-{task}.jsonl'
 path.parent.mkdir(exist_ok=True)
 data=''.join(json.dumps(d)+'\n' for d in valid)
 if not path.exists():path.write_text(data)
 assert data==path.read_text()
 raw=external.import_responses(path,inputs)
 return grade.explicit(task,rows,raw,viewspec[task]),metrics(log)
def summary(rows):
 hist=[r.counts for r in rows]
 counts=list(map(sum,zip(*hist)))
 units=grade.parts(rows,lambda r:r.unit)
 prior=[]
 for block in units.values():
  mass=[a-b for a,b in zip(counts,map(sum,zip(*(r.counts for r in block))))]
  prior.extend(grade.loss([n/sum(mass) for n in mass],r.counts) for r in block)
 return dict(rows=len(rows),votes=sum(counts),units=len(units),prior=fmean(prior),
  uniform=1-1/len(counts),panel=fmean(1-sum((x/sum(v))**2 for x in v) for v in hist))
def main():
 results={'tasks':{},'format':{}}
 for p in providers:
  f=json.loads((W/'hosted'/f'{p}-first.jsonl').read_text())
  results['format'][p]=dict(**metrics([f]),valid=parse(f['text'],8) is not None)
 for task in sources:
  rows=sc.cases(task,sources[task]); inputs=plan(task,rows,viewspec[task])
  report=dict(**summary(rows),prompts=len(inputs),digest=sc.stamp(list(inputs)),direct={},local={},gaps={})
  results['tasks'][task]=report
  print(task,report['rows'],report['votes'],report['digest'],flush=True)
  predictions={}
  for p in providers:
   data=direct(rows,task,p,inputs)
   if data is None:continue
   ps,details=data
   predictions[p]=ps['full']
   record=grade.analyze(task,rows,ps)
   report['direct'][p]=dict(**record,run=details)
   print(p,compact([r['loss'] for r in record['views'].values()]),compact(record.get('interval')),record.get('paired',{}).get('pool'),flush=True)
  for p in ['tiny','mid']:
   path=W/'logs'/f'{p}-{task}.jsonl'
   if not path.exists() or len(path.read_text().splitlines())!=len(rows):continue
   ps,extra=grade.restricted(rows,path)
   report['local'][p]=dict(**grade.analyze(task,rows,ps),**extra)
  if task in ('pairs','csc','cei'):
   for a,b in combinations(predictions,2):
    gap={r.key:grade.primary(r,predictions[a][r.key])-grade.primary(r,predictions[b][r.key]) for r in rows}
    report['gaps'][a+'-'+b]=dict(delta=fmean(gap.values()),interval=grade.bootstrap(rows,gap))
  export(results)
if __name__=='__main__':main()
