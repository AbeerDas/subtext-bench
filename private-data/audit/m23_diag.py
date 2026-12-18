import json,os,sys,hashlib,statistics
sys.path.insert(0,'/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench')
from study_cases import stamp
from forecast_task import parse
from diagnostics import controls
W='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work/'
jobs=list(controls(os.path.expanduser('~/Downloads/circa-data.tsv')))
for p,nm in [('openai','GPT-4.1 mini'),('anthropic','Haiku'),('sail','DeepSeek'),('ollama','Gemma')]:
    log=[json.loads(s) for s in open(W+f'hosted/{p}-diagnostics.jsonl')]
    orig={r['hash']:parse(r['text'],8) for r in map(json.loads,open(W+f'normalized/{p}-pairs.jsonl'))}
    d={'repeat':[],'reverse':[]}; target=None
    for e,(label,i,pr) in zip(log,jobs):
        if label=='repeat': target=orig[stamp(pr)]
        if label in d:
            v=parse(e['text'],8)
            if v is None or target is None: continue
            if label=='reverse': v=v[::-1]
            d[label].append(sum(abs(a-b) for a,b in zip(target,v))/200)
    print(f"{nm:13s} repeat {statistics.fmean(d['repeat']):.3f} (n {len(d['repeat'])}) reverse {statistics.fmean(d['reverse']):.3f} (n {len(d['reverse'])})")
