import sys,os,json,re
from pathlib import Path
R='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench'
sys.path.insert(0,R)
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
import external, study_cases as sc
src=dict(smoke=os.path.expanduser('~/Downloads/circa-data.tsv'),pairs=os.path.expanduser('~/Downloads/circa-data.tsv'),contrast=os.path.expanduser('~/Downloads/circa-data.tsv'),cei=W/'cei',csc=os.path.expanduser('~/Downloads/data_part2.csv'))
doc=open(R+'/docs/comparison.md').read()+open(R+'/docs/portability.md').read()
pilot=json.load(open(R+'/results/pilot.json'))
for t,s in src.items():
    plan,_=external.build_plan(t,str(s))
    d=sc.stamp(list(plan))
    pj=pilot.get('tasks',{}).get(t,{}).get('digest')
    print(t,d[:12],'in docs:',d in doc,'pilot.json digest match:',pj==d if pj else 'n/a')
