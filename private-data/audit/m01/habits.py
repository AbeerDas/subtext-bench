import csv
from collections import Counter
from pathlib import Path
W=Path('/Users/abeerdas/Documents/Codex/2026-12-17/i-gave-full-access-so-be/work/cei')
E=['anger','anticipation','disgust','fear','joy','sadness','surprise','trust']
for f in sorted(W.glob('data_*.csv')):
    rs=list(csv.DictReader(open(f,encoding='utf-8-sig')))
    names=[k for k in rs[0] if k and k.startswith('sl_plutchik_primary_')]
    print(f.stem[5:], 'n', len(rs))
    for i,n in enumerate(names):
        c=Counter(r[n].strip().lower() for r in rs)
        print('  reader%d'%(i+1), ' '.join(f'{e[:4]}{100*c[e]/len(rs):3.0f}' for e in E), 'other' if set(c)-set(E) else '')
