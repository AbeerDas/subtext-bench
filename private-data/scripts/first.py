import os,json,time
from pathlib import Path
import circa_task as ct
import study_cases as sc
from service import ROOT,SPECS,call
sc.check(os.environ['TSV'],sc.CIRCA_SHA)
item=ct.load_items(os.environ['TSV'])[0]
for p in ['sail','ollama','openai','anthropic']:
 f=ROOT/(p+'-first.jsonl')
 if f.exists():continue
 with f.open('x') as h:
  r=call(p,item.prompt)
  print(p, r['status'], {a:r.get(a) for a in ['input','output','usd','resolved','finish']},ct.parse(r.get('text')),flush=True)
  r['id']=item.case_id
  h.write(json.dumps(r)+'\n')
 time.sleep(.75)
