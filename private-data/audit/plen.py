import sys,os
from pathlib import Path
R='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench'
sys.path.insert(0,R)
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
import external
src=dict(smoke=os.path.expanduser('~/Downloads/circa-data.tsv'),pairs=os.path.expanduser('~/Downloads/circa-data.tsv'),contrast=os.path.expanduser('~/Downloads/circa-data.tsv'),cei=W/'cei',csc=os.path.expanduser('~/Downloads/data_part2.csv'))
for t,s in src.items():
    plan,size=external.build_plan(t,str(s))
    L=sorted(len(x.encode()) for x in plan.values())
    print(f'{t:8s} prompts={len(plan)} bytes min={L[0]} median={L[len(L)//2]} max={L[-1]} over2350={sum(x>=2350 for x in L)}')
