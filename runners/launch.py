import sys,os,json,time,hashlib,concurrent.futures
from pathlib import Path
from service import ROOT,SPECS,call
from study_cases import cases,stamp
from forecast_task import parse,plan,prompt
task=sys.argv[1]
src={'smoke':os.environ['TSV'],'pairs':os.environ['TSV'],'cei':os.environ['W']+'/cei','csc':os.environ['CSC']}[task]
rows=cases(task,src)
views=['full'] if task=='smoke' else list(rows[0].views)
jobs=plan(task,rows,views)
# Run the same first input as v1 on the 100-case smoke set before committing to the full run.
if task=='smoke':
 first=prompt(task,rows[0],'full')
 jobs={stamp(first):first,**jobs}
nchoices=len(rows[0].options)
name=task+'-v2'
last=int(sys.argv[2])
def runner(p):
 path=ROOT/(p+'-'+name+'.jsonl')
 with path.open('a+') as f:
  import fcntl
  fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
  f.seek(0)
  existing=[json.loads(s) for s in f]
  already={row['hash'] for row in existing if row['status']==200}
  if any(row['hash'] not in jobs for row in existing): raise ValueError()
  invalid=sum(parse(row['text'],nchoices)==None for row in existing if row['status']==200)
  for i,(key,text) in enumerate(list(jobs.items())[:last]):
   if key in already:continue
   r=call(p,text)
   r.update(hash=key)
   f.write(json.dumps(r)+'\n')
   f.flush()
   if r['status']!=200:
    print(name,p,i+1,'stop',r['status'],flush=True)
    return
   value=parse(r['text'],nchoices)
   invalid+=value is None
   if i%25==24 or i==0 or i+1==len(jobs):
    print(name,p,i+1,'invalid',invalid,r.get('finish'),r['input'],r['output'],value if i==0 else '',flush=True)
   time.sleep(max(0.15,0.72-r['elapsed']))
print(name,len(jobs),stamp(list(jobs)),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 list(pool.map(runner,sys.argv[3:] or list(SPECS)))
