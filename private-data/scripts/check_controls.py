from service import ROOT,SPECS,call
from diagnostics import controls
import json, time, os, concurrent.futures
jobs=list(controls(os.environ['TSV']))
assert len(jobs)==29
def runner(p):
 f=ROOT/f'{p}-diagnostics.jsonl'
 with f.open('x') as out:
  for group,i,prompt in jobs:
   r=call(p,prompt,220 if group=='fictional' else 128)
   r.update(group=group,i=i)
   out.write(json.dumps(r)+'\n');out.flush()
   if r['status']!=200:print(p,group,i,r['status'],flush=True);break
   time.sleep(.3)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 list(pool.map(runner,SPECS))
