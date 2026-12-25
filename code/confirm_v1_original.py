"""FROZEN TEST. python code/confirm.py disc        -> reproduces discovery numbers
   python code/confirm.py hold --unseal   -> the ONE holdout run (needs raw_sealed/firms/2020..2023.csv and build_heat.py hold)"""
import sys,pandas as pd,numpy as np
from pathlib import Path; sys.path.insert(0,str(Path(__file__).parent))
from split import fac_disc
which=sys.argv[1]
if which=='hold' and '--unseal' not in sys.argv: sys.exit('sealed: add --unseal')
Y1=2019 if which=='disc' else 2023
G={'3311':'steel','3312':'steel','3315':'steel','3273':'cement','3274':'lime'}
f=pd.read_parquet(f'out/fac_{which}.parquet').set_index('id'); h=pd.read_parquet(f'out/heat_{which}.parquet')
f['c']=f.naics.astype(str).str[:4].map(G); f=f[f.c.notna()]
h=h[(h.d<=1.5)&h.id.isin(f.index)].drop_duplicates(['id','night'])
n=h.groupby(['id',h.night.dt.year.rename('y')]).size().unstack(fill_value=0).reindex(columns=range(2012,Y1+1),fill_value=0)
R=[(i,f.c[i],y,n.at[i,y-1],n.at[i,y],f.at[i,f'e{y-1}'],f.at[i,f'e{y}']) for i in n.index for y in range(2013,Y1+1) if n.at[i,y-1]>=20]
p=pd.DataFrame(R,columns='id c y n0 n1 e0 e1'.split()); p=p[p.e0>0]
p['big']=~(p.e1>=.75*p.e0); p['ten']=~(p.e1>=.90*p.e0); p['cold']=p.n1<=.5*p.n0
def test(p,lab,B=5000,seed=20261225):
    rng=np.random.default_rng(seed); rd=lambda c,b:b[c].mean()-b[~c].mean()
    c,b=p.cold.values,p.big.values; o=rd(c,b)
    grp=[g for g in p.groupby(['c','y']).indices.values()]; k=0
    for _ in range(B):
        z=b.copy()
        for g in grp: z[g]=rng.permutation(z[g])
        k+=rd(c,z)>=o-1e-12
    F=list(p.reset_index(drop=True).groupby('id').indices.values()); bs=[]
    for _ in range(B):
        ix=np.concatenate([F[j] for j in rng.integers(0,len(F),len(F))]); cc=c[ix]
        if cc.any(): bs.append(rd(cc,b[ix]))
    lo,hi=np.percentile(bs,[2.5,97.5]); pv=(k+1)/(B+1)
    print(f'{lab}: plant-years {len(p)} plants {p.id.nunique()} cold {c.sum()} | P(fall>=25%|cold) {b[c].mean():.3f} vs {b[~c].mean():.3f} diff {o:+.3f} CI [{lo:+.3f},{hi:+.3f}] perm p {pv:.4f} | >=10% fall {p.ten[p.cold].mean():.3f} vs {p.ten[~p.cold].mean():.3f}')
    return o,lo,pv
if which=='disc': test(p,'discovery')
else:
    dis=p.id.map(fac_disc); D=f.loc[[i for i in f.index if fac_disc(i)]]
    near=[i for i in p.id.unique() if not fac_disc(i) and (np.hypot((D.lat-f.lat[i])*111.2,(D.lon-f.lon[i])*111.2*np.cos(np.radians(f.lat[i])))<4).any()]
    a=p[~dis&~p.id.isin(near)]
    if a.cold.sum()<15: sys.exit('INCONCLUSIVE: fewer than 15 cold plant-years')
    o,lo,pv=test(a,'PRIMARY unseen plants 2013-23')
    print('CONFIRMED' if (o>=.15 and lo>0 and pv<.01) else 'FAILED')
    for lab,q in {'sec: unseen plants 2020-23':a[a.y>=2020],'sec: discovery plants 2020-23':p[dis&(p.y>=2020)],**{'sec: '+k:a[a.c==k] for k in ('steel','cement','lime')}}.items():
        if q.cold.sum()>2: test(q,lab)
