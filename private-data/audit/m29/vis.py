import json,sys,re
from collections import Counter
from statistics import fmean,median
R='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/outputs/subtext-bench'
sys.path.insert(0,R)
from forecast_task import parse
W='/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work'
for m in ['astra','opus']:
    rs=[json.loads(l) for l in open(f'{W}/round2/{m}-cei.jsonl')]
    groups={'base':[r for r in rs if r['output']<=20],'mid21-40':[r for r in rs if 20<r['output']<=40],'long>40':[r for r in rs if r['output']>40]}
    for g,x in groups.items():
        if not x: continue
        L=[len(r['text']) for r in x]
        inval=sum(parse(r['text'],8) is None for r in x)
        # shape: is the visible text a bare bracketed array (allow whitespace)?
        bare=sum(bool(re.fullmatch(r'\s*\[[\d,\s]*\]\s*',r['text'])) for r in x)
        spaced=sum(', ' in r['text'] for r in x)
        newline=sum('\n' in r['text'] for r in x)
        print(m,g,'n',len(x),'chars min/median/max',min(L),median(L),max(L),'mean %.1f'%fmean(L),'invalid',inval,'bare array',bare,'has ", "',spaced,'has newline',newline)
    # longest text group membership
    mx=max(rs,key=lambda r:len(r['text']))
    print(m,'longest visible chars',len(mx['text']),'its output tokens',mx['output'])
    # chars of top-5 longest with tokens
    top=sorted(rs,key=lambda r:-len(r['text']))[:6]
    print(m,'top visible lengths (chars,tokens)',[(len(r['text']),r['output']) for r in top])
