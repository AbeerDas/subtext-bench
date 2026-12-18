from pathlib import Path
from forecast_task import parse
import os,collections,statistics,json
total=0
for file in sorted((Path(os.environ['W'])/'hosted').glob('*.jsonl')):
 r=[json.loads(l) for l in file.open() if l.strip()]
 if not r: continue
 spend=sum(v.get('usd',0) for v in r)
 total+=spend
 print(file.stem,len(r),collections.Counter(v['status'] for v in r),sum(parse(v.get("text"),2 if 'csc' in file.stem else 8)!=None for v in r),'valid',round(spend,5),'USD',round(statistics.mean(v['elapsed'] for v in r),2),'s')
print(round(total,6))
