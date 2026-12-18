import json, os, sys
from pathlib import Path
REPO=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench')
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
sys.path.insert(0,str(REPO))
import grade, external, study_cases as sc
from forecast_task import plan
TSV=os.path.expanduser('~/Downloads/circa-data.tsv'); CSC=os.path.expanduser('~/Downloads/data_part2.csv')
SRC=dict(smoke=TSV,pairs=TSV,cei=W/'cei',csc=CSC,contrast=TSV)
VIEWS=dict(smoke=['full'],pairs=['answer','qa','full'],cei=['answer','full'],csc=['answer','full'],contrast=['full'])
PROV=['openai','anthropic','sail','ollama']
NAME=dict(openai='GPT-4.1 mini',anthropic='Haiku 4.5',sail='DeepSeek V4.1 Flash',ollama='Gemma 4 31B',astra='GPT-6.3 Astra',opus='Opus 5.5')
def load(task):
    rows=sc.cases(task,SRC[task]); inputs=plan(task,rows,VIEWS[task])
    out={}
    for p in PROV:
        raw=external.import_responses(W/'normalized'/f'{p}-{task}.jsonl',inputs)
        out[p]=grade.explicit(task,rows,raw,VIEWS[task])
    if task=='cei':
        for p in ('astra','opus'):
            recs=[json.loads(l) for l in open(W/'round2'/f'{p}-cei.jsonl')]
            raw={r['hash']:r['text'] for r in recs if r.get('status')==200 and r.get('arm','cei')=='cei'}
            full_inputs=plan(task,rows,['full'])
            raw={k:v for k,v in raw.items() if k in full_inputs}
            if len(raw)==len(full_inputs):
                out[p]=grade.explicit(task,rows,raw,['full'])
    return rows,out
