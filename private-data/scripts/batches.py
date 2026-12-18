from pathlib import Path
from service import ROOT,SPECS,call
from external import build_plan
from forecast_task import parse
from concurrent.futures import ThreadPoolExecutor,wait,FIRST_COMPLETED
from collections import Counter
import json,os,sys,fcntl,time,hashlib,threading
sources=dict(contrast=os.environ['TSV'],smoke=os.environ['TSV'],pairs=os.environ['TSV'],cei=os.environ['W']+'/cei',csc=os.environ['CSC'])
plans={name:build_plan(name,sources[name]) for name in sys.argv[1].split(',')}
def evaluate(provider,task):
 jobs,size=plans[task]
 file=ROOT/(provider+'-'+task+'-v2.jsonl')
 with file.open('a+') as f:
  fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
  f.seek(0)
  old=[json.loads(s) for s in f]
  for r in old:
   if r['hash'] not in jobs or r['model']!=SPECS[provider][0]:raise RuntimeError()
  done={r['hash'] for r in old if r['status']==200}
  assert len(done)==sum(r['status']==200 for r in old)
  fails=Counter(r['hash'] for r in old if r['status']!=200)
  todo=[key for key in jobs if key not in done]
  if not todo:return True
  invalid=sum(parse(r['text'],size)==None for r in old if r['status']==200)
  # Bounded outstanding work and start pacing, with a manual stop file.
  pending={}; next_start=0; wait_until=0; halt=False
  workers={'openai':2,'anthropic':2,'sail':4,'ollama':2}[provider]
  with ThreadPoolExecutor(max_workers=workers) as pool:
   while todo or pending:
    if (ROOT/'STOP').exists(): halt=True
    if not halt and todo and len(pending)<workers and time.monotonic()>=max(next_start,wait_until):
     key=todo.pop(0)
     pending[pool.submit(call,provider,jobs[key])]=key
     next_start=time.monotonic()+0.45
    if not pending:
     if halt:break
     time.sleep(.05)
     continue
    for result in wait(pending,timeout=0.08,return_when=FIRST_COMPLETED)[0]:
     key=pending.pop(result)
     r=result.result(); r['hash']=key
     f.write(json.dumps(r)+'\n');f.flush()
     if r['status']!=200:
      fails[key]+=1
      print(task,provider,len(done),'transport',r['status'],fails[key],flush=True)
      if r['status'] in (0,408,429,500,502,503,504,529) and fails[key]<3 and sum(fails.values())<=22:
       todo.append(key);wait_until=time.monotonic()+(10 if r['status']==429 else 2)*fails[key]
      else:halt=True
     else:
      done.add(key)
      invalid+=parse(r['text'],size)==None
      if len(done)%100==0 or len(done)==len(jobs) or len(done)==1:
       print(task,provider,len(done),len(jobs),'invalid',invalid,flush=True)
  return len(done)==len(jobs)
def run(p):
 for task in plans:
  if not evaluate(p,task):print(p,'paused',task,flush=True);return
with ThreadPoolExecutor(max_workers=4) as pool:
 list(pool.map(run,sys.argv[2:] or list(SPECS)))
