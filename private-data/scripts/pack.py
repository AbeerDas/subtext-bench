import os,json
from pathlib import Path
w=Path(os.environ['W'])
d={**json.loads((w/'results.json').read_text()),**json.loads((w/'extras.json').read_text())}
def check(o):
 if isinstance(o,dict):
  assert not set(o)&{'messages','text','prompt','response','case_id','id','user','token','key','api_key','headers','path','file','sample'},set(o)
  for v in o.values():check(v)
 if isinstance(o,list):
  for v in o:check(v)
 if isinstance(o,str):assert len(o)<90 and '/Users/' not in o
check(d)
assert sum(r['returned'] for r in d['totals'].values())==7776
assert sum(d['tasks'][name]['votes'] for name in ['pairs','contrast','cei','csc'])==3524
assert sum(d['tasks'][name]['rows'] for name in ['pairs','contrast','cei','csc'])==956
Path('results/pilot.json').write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
