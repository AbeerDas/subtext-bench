import sys,json,os,time,fcntl,datetime,hashlib,re
from pathlib import Path
from access import query
SPECS=dict(openai=('gpt-4.1-mini-2025-04-14',.40,1.60),anthropic=('claude-haiku-4-5-20251001',1,5),sail=('deepseek-ai/DeepSeek-V4.1-Flash-1214',.09,.30),ollama=('gemma4:31b',.14,.40))
ROOT=Path(__file__).parent/'hosted'
os.umask(0o077)
ROOT.mkdir(exist_ok=True)
def reserve(p,request):
 with (ROOT/'reservations').open('a+') as f:
  fcntl.flock(f,fcntl.LOCK_EX)
  f.seek(0)
  if sum(1 for line in f)>=7800: raise RuntimeError('Stop. Internal $78 reservation limit.')
  f.write(f'{time.time()} {p} {hashlib.sha256(json.dumps(request,sort_keys=True).encode()).hexdigest()}\n')
  f.flush()
def call(p,prompt,limit=128):
 model,rate,out_rate=SPECS[p]
 assert len(prompt.encode())<3000 and 0 < limit <= 300
 req=dict(model=model,messages=[dict(role='user',content=prompt)],temperature=0,max_tokens=limit)
 addr='/v1/chat/completions'
 if p=='openai': req.update(store=False)
 if p=='sail': req.update(reasoning_effort='none')
 if p=='anthropic': addr='/v1/messages'
 if p=='ollama':
  addr='/api/chat'
  req=dict(model=model,messages=req['messages'],stream=False,think=False,options=dict(temperature=0,num_predict=limit))
 reserve(p,req)
 start=time.time()
 status,r=query(p,addr,req)
 entry=dict(provider=p,model=model,started=start,elapsed=time.time()-start,status=status,
    input_sha=hashlib.sha256(prompt.encode()).hexdigest())
 if status!=200:return entry
 try:
  if p in ('sail','openai'):
   c=r['choices'][0]
   text=c['message']['content']
   a,b=r['usage']['prompt_tokens'],r['usage']['completion_tokens']
   end=c['finish_reason']
  elif p=='anthropic':
   text=''.join(x['text'] for x in r['content'] if x['type']=='text')
   a,b=r['usage']['input_tokens'],r['usage']['output_tokens']
   end=r['stop_reason']
  else:
   text=r['message']['content']
   a,b=r['prompt_eval_count'],r['eval_count']
   end=r['done_reason']
  if type(a)!=int or type(b)!=int or not 0<a<4000 or not 0<=b<=500:raise ValueError()
  entry.update(text=text or '',input=a,output=b,resolved=r['model'],finish=end,usd=(a*rate+b*out_rate)*1e-6)
 except Exception:entry.update(status=-1)
 return entry
