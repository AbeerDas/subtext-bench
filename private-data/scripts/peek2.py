import os,sys
from pathlib import Path
import grade,external
from study_cases import cases,EMOTIONS
from statistics import mean
w=Path(os.environ['W']);rows=cases('cei',w/'cei')
jobs,_=external.build_plan('cei',w/'cei')
print(EMOTIONS,len(jobs),max(len(x.encode()) for x in jobs.values()))
fs={k:grade.explicit('cei',rows,external.import_responses(w/'normalized'/f'{k}-cei.jsonl',jobs),['full'])['full'] for k in ('openai','anthropic','sail','ollama')}
for name,g in {'all':rows,**grade.parts(rows,lambda r:r.group)}.items():
 print(name, 'human', [round(100*mean(r.counts[j]/3 for r in g),1) for j in range(8)])
 for p,ps in fs.items():
  sub=[ps[r.key] for r in g if ps[r.key]]
  print(p, [round(100*mean(r[j] for r in sub),1) for j in range(8)], round(grade.score_view(g,ps)['valid_only'],4))
