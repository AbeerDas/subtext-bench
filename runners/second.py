"""Local-only, aggregate reporting handled separately. One request per prompt per arm."""
from pathlib import Path
import os, sys, json, time, datetime, fcntl, threading, hashlib, concurrent.futures as ft
from collections import Counter
from access import query
from study_cases import cases,stamp
from forecast_task import plan,parse
os.umask(0o077)
w=Path(os.environ['W'])
root=w/'round2'
spec={'astra':('openai','gpt-6.3-astra',8,40,1024),'opus':('anthropic','claude-opus-5-5',4,20,1024),
      'g54':('openai','gpt-5.4-2026-03-05',2.5,15,128),'sonnet':('anthropic','claude-sonnet-4-6',3,15,128),
      'mini':('openai','gpt-4.1-mini-2025-04-14',.4,1.6,128),'haiku':('anthropic','claude-haiku-4-5-20251001',1,5,128)}
def reserve(label,amount,settlement=False):
 with (root/'ledger').open('a+') as f:
  fcntl.flock(f,fcntl.LOCK_EX)
  f.seek(0)
  if not settlement and (sum(float(l.split()[0]) for l in f)+amount>35 or (root/'STOP').exists()):
   raise RuntimeError('Budget or stop flag')
  f.write(f'{amount:.9f} {time.time()} {label}\n')
  f.flush()
def request(m,txt):
 p,model,inp,out,cap=spec[m]
 assert 0<len(txt.encode())<2350
 req=dict(model=model,messages=[dict(role='user',content=txt)])
 if p=='openai':
  addr='/v1/chat/completions'
  req.update(store=False,max_completion_tokens=cap)
  if m=='astra':req.update(reasoning_effort='low')
  else:
   req.update(temperature=0)
   if m=='g54':req.update(reasoning_effort='none')
 else:
  addr='/v1/messages'
  req.update(max_tokens=cap)
  if m=='opus':req.update(output_config={'effort':'low'})
  else:req.update(temperature=0)
 return p,addr,req
def call(m,txt,arm):
 p,addr,req=request(m,txt)
 _,model,inp,out,cap=spec[m]
 h=stamp(txt)
 label=f'{m}-{arm}-{h}'
 ceiling=((len(txt.encode())+768)*inp+cap*out)*1e-6
 reserve(label,ceiling)
 start=time.time()
 code,res=query(p,addr,req)
 item=dict(hash=h,model=model,arm=arm,started=start,elapsed=time.time()-start,status=code,request_hash=stamp(req))
 if code!=200:return item
 try:
  usage=res['usage']
  if p=='openai':
   c=res['choices'][0]; text=c['message']['content']; end=c['finish_reason']
   x,y=usage['prompt_tokens'],usage['completion_tokens']
  else:
   text=''.join(x['text'] for x in res['content'] if x['type']=='text');end=res['stop_reason']
   x,y=usage['input_tokens'],usage['output_tokens']
  assert 0<x<=len(txt.encode())+768 and 0<=y<=cap and res['model']==model
  usd=(x*inp+y*out)*1e-6
  item.update(text=text or '',finish=end,input=x,output=y,resolved=res['model'],usd=usd)
  reserve(label,usd-ceiling,True)
 except (AssertionError,KeyError,TypeError,IndexError):
  item['status']=-1
  print(m,'unexpected response',res.get('model')==model,flush=True)
 return item
def build(arm):
 if arm in ('cei','contrast'):
  rows=cases(arm,w/'cei' if arm=='cei' else os.environ['TSV'])
  return plan(arm,rows,['full'])
 from emotion_design import arm_plan
 return arm_plan(cases('cei',w/'cei'),arm)
def valid(arm,text):
 if arm in ('cei','contrast'):return parse(text,8)!=None
 from emotion_design import decode
 return decode(arm,text) is not None
def run(m,arms,limit):
 for arm in arms:
  jobs=build(arm)
  with (root/f'{m}-{arm}.jsonl').open('a+') as f:
   fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
   f.seek(0)
   records=[json.loads(l) for l in f]
   assert all(r['hash'] in jobs and r['model']==spec[m][1] and r['request_hash']==stamp(request(m,jobs[r['hash']])[2]) for r in records)
   done={r['hash'] for r in records if r['status']==200}
   assert len(done)==sum(r['status']==200 for r in records)
   errs=Counter(r['hash'] for r in records if r['status']!=200)
   todo=[k for k in list(jobs)[:limit] if k not in done]
   invalid=sum(not valid(arm,r['text']) for r in records if r['status']==200)
   workers=5 if m in ('astra','opus') else 3
   inflight={}; pause=0; stop=False
   with ft.ThreadPoolExecutor(max_workers=workers) as pool:
    while todo or inflight:
     if (root/'STOP').exists():stop=True
     if todo and not stop and len(inflight)<workers and time.monotonic()>=pause:
      k=todo.pop(0)
      inflight[pool.submit(call,m,jobs[k],arm)]=k
      pause=time.monotonic()+.42
     if not inflight:
      if stop:break
      time.sleep(.1);continue
     for fut in ft.wait(inflight,.08,return_when=ft.FIRST_COMPLETED)[0]:
      k=inflight.pop(fut);r=fut.result()
      f.write(json.dumps(r)+'\n');f.flush()
      if r['status']!=200:
       errs[k]+=1
       print(m,arm,'failure',r['status'],len(done),flush=True)
       if r['status'] in (0,408,429,500,502,503,504,529) and errs[k]<4 and sum(errs.values())<25 and limit>1:
        todo.append(k);pause=time.monotonic()+(16 if r['status']==429 else 2)*errs[k]
       else:stop=True
      else:
       done.add(k);invalid+=not valid(arm,r['text'])
       if len(done)==1 or len(done)%50==0 or len(done)==len(jobs):print(m,arm,len(done),len(jobs),invalid,r['finish'],r['input'],r['output'],round(r['elapsed'],2),flush=True)
       if len(done)>=10 and invalid>max(8,len(done)*.4):stop=True
   if stop or len(done)<len(jobs):return
if __name__=='__main__':
 with ft.ThreadPoolExecutor(max_workers=3) as pool:
  list(pool.map(lambda m:run(m,sys.argv[1].split(','),int(sys.argv[2])),sys.argv[3:]))
