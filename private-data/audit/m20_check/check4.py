"""Design projections from crossed variance components (items x fixed readers within subtype). Aggregates only."""
from itertools import combinations
import numpy as np
__file__ = __file__.replace('check4.py', 'check3.py'); src = open(__file__).read()
exec(src.split("print(f'softened jackknife")[0].replace("print('softened base'", "_=('softened base'"))

def comps(L):
    out = []
    for a, b in combinations(range(M), 2):
        Dm = L[a] - L[b]; parts = []
        for k in kinds:
            X = Dm[G == k]; I, J = X.shape
            rm, cm, gm = X.mean(1), X.mean(0), X.mean()
            msr = J*((rm-gm)**2).sum()/(I-1); msc = I*((cm-gm)**2).sum()/(J-1)
            mse = ((X - rm[:, None] - cm[None] + gm)**2).sum()/((I-1)*(J-1))
            parts.append((I, max(0., (msr-mse)/J), max(0., (msc-mse)/I), mse))
        out.append(parts)
    return out
def var(parts, item_mult=1, readers=3):
    Ntot = sum(I for I, *_ in parts)*item_mult
    return sum(((I*item_mult)/Ntot)**2 * (sa/(I*item_mult) + sb/readers + se/(I*item_mult*readers)) for I, sa, sb, se in parts)
for label, Lx in (('softened', L), ('raw', None)):
    if Lx is None:
        P, invalid = P0, inv0
        V, G, N = np.array([colvotes[r.key] for r in rows]), np.array([r.group for r in rows]), len(rows)
        Lx = per_vote_loss(V)
    C = comps(Lx)
    r = lambda **kw: np.median([np.sqrt(var(p, **kw)/var(p)) for p in C])
    share_reader = np.median([sum(((I/sum(i for i,*_ in p))**2)*sb/3 for I, sa, sb, se in p)/var(p) for p in C])
    print(f'{label}: reader-population share of SE^2 median {share_reader:.0%}; SE multiplier vs today: '
          f'10 readers/item x{r(readers=10):.2f}, 6 readers/item x{r(readers=6):.2f}, 2x items same 3 readers x{r(item_mult=2):.2f}')
