"""Aggregate-only: categorize invalid forecasts and output token use. Prints counts, no text."""
import json, re, sys, statistics, collections
from pathlib import Path
REPO='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench'
sys.path.insert(0,REPO)
from forecast_task import parse
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work')
SIZE=dict(smoke=8,pairs=8,cei=8,csc=2,contrast=8)
def category(t,size):
    s=t.strip()
    if not s: return 'empty'
    fenced=s.startswith('```')
    m=re.search(r'\[[^\[\]]*\]',s)
    if not m: return 'no_array'
    try: arr=json.loads(m.group(0))
    except Exception: return 'array_unparseable'
    if not isinstance(arr,list) or len(arr)!=size: return 'wrong_length'
    if not all(isinstance(x,(int,float)) and not isinstance(x,bool) for x in arr): return 'non_number'
    extra = 'fenced' if fenced else ('extra_text' if m.group(0)!=s else 'bare')
    if any(isinstance(x,float) for x in arr): return extra+'_float'
    tot=sum(arr)
    if tot!=100: return extra+f'_sum_off_by_{abs(tot-100) if abs(tot-100)<=5 else ">5"}'
    return extra+'_valid_inside'
for f in sorted((W/'hosted').glob('*-v2.jsonl')):
    prov,task=f.name.split('-')[0],f.name.split('-')[1]
    rs=[json.loads(l) for l in f.open()]; ok=[r for r in rs if r['status']==200]
    bad=[r for r in ok if parse(r['text'],SIZE[task]) is None]
    outs=[r['output'] for r in ok]
    if bad:
        print(prov,task,'returned',len(ok),'invalid',len(bad),dict(collections.Counter(category(r['text'],SIZE[task]) for r in bad)),'finish',dict(collections.Counter(r['finish'] for r in bad)))
print('--- round 2')
for m in ['astra','opus']:
    rs=[json.loads(l) for l in open(W/'round2'/f'{m}-cei.jsonl')]
    outs=sorted(r['output'] for r in rs)
    bad=[r for r in rs if parse(r['text'],8) is None]
    good=[r for r in rs if parse(r['text'],8) is not None]
    print(m,'finish',dict(collections.Counter(r['finish'] for r in rs)),'out median',statistics.median(outs),'p90',outs[int(.9*len(outs))],'max',outs[-1],
          'n_out>40',sum(o>40 for o in outs),'invalid',len(bad),dict(collections.Counter(category(r['text'],8) for r in bad)),
          'invalid_out_tokens',sorted(r['output'] for r in bad),
          'valid_out_median',statistics.median(r['output'] for r in good),
          'mean_input',round(statistics.fmean(r['input'] for r in rs),1))
