from service import ROOT,SPECS,call
from diagnostics import cake_format_check,parse_cake
import json,time,concurrent.futures
def runner(p):
 with (ROOT/f'{p}-cakeB.jsonl').open('x') as out:
  for i,prompt in cake_format_check():
   r=call(p,prompt,128)
   r.update(i=i)
   out.write(json.dumps(r)+'\n');out.flush()
   if r['status']!=200:break
   print(p,i, bool(parse_cake(r['text'])),flush=True)
   time.sleep(.4)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 list(pool.map(runner,SPECS))
