"""FROZEN TEST, version 2 (see CHANGES_BEFORE_UNSEALING.md for each difference from confirm_v1_original.py).
python code/confirm.py disc            discovery half only
python code/confirm.py hold --unseal   the ONE holdout run"""
import sys,pandas as pd,numpy as np
from pathlib import Path; sys.path.insert(0,str(Path(__file__).parent))
from split import fac_disc
which=sys.argv[1]
if which=='hold' and '--unseal' not in sys.argv: sys.exit('sealed: add --unseal')
Y1=2019 if which=='disc' else 2023; YRS=range(2012,Y1+1)
V1={'3311','3312','3315','3273','3274'}                      # original scope, used only for the leakage buffer
def industry(n):                                            # actual furnaces and kilns only
    n=str(n)
    if n[:4] in('3311','3312') or n[:5]=='33151': return 'steel'
    return {'327310':'cement','327410':'lime'}.get(n[:6])
MISS={2012:23,2019:1,2021:1,2022:16,2023:3}                 # nights with no S-NPP night data anywhere in the US file
AV={y:(366 if y%4==0 else 365)-MISS.get(y,0) for y in YRS}
F=pd.read_parquet(f'out/fac_{which}.parquet').set_index('id'); H=pd.read_parquet(f'out/heat_{which}.parquet')
F['nc']=F.naics.astype(str).str[:6]; F['c']=F.nc.map(industry); f=F[F.c.notna()].copy()
def km(la,lo,D): return np.hypot((D.lat-la)*111.2,(D.lon-lo)*111.2*np.cos(np.radians(la)))
# --- merge plants whose 1.5 km circles overlap (<3 km apart) into one site
site={i:i for i in f.index}
def root(i):
    while site[i]!=i: i=site[i]
    return i
for i in f.index:
    for j in f.index[km(f.lat[i],f.lon[i],f)<3]:
        a,b=sorted((root(i),root(j))); site[b]=a
f['site']=[root(i) for i in f.index]
E=[f'e{y}' for y in YRS]; em=f.groupby('site')[E].sum(min_count=1)
big1=f.sort_values('e2012',ascending=False,na_position='last').groupby('site').c.first()
h=H[(H.d<=1.5)&H.id.isin(f.index)].copy(); h['site']=h.id.map(f.site); h['y']=h.night.dt.year
n=h.drop_duplicates(['site','night']).groupby(['site','y']).size().unstack(fill_value=0).reindex(columns=YRS,fill_value=0)
P=F[F[E].notna().any(axis=1)]; first=P[E].notna().values.argmax(axis=1)+2012
def newid(s,y,e0,e1):                                       # a new facility ID next door takes over the emissions
    m=f[f.site==s]; near=pd.Series(False,index=P.index)
    for i in m.index: near|=km(m.lat[i],m.lon[i],P)<3
    k=near&(first>=y)&(first<=y+1)&~P.index.isin(m.index)
    add=P.loc[k,[c for c in (f'e{y}',f'e{y+1}') if c in P]].max(axis=1).sum()
    return add>0 and (0 if np.isnan(e1) else e1)+add>=.75*e0
R=[]
for s in n.index:
    for y in YRS[1:]:
        n0,n1,e0,e1=n.at[s,y-1],n.at[s,y],em.at[s,f'e{y-1}'],em.at[s,f'e{y}']
        if n0<20 or not e0>0: continue
        big=not e1>=.75*e0; gone=not e1>0; why=''
        if gone and e0<25000: why='below reporting threshold'
        elif gone and any(em.at[s,f'e{z}']>=.75*e0 for z in YRS if z>y): why='reporting gap, came back'
        elif big and newid(s,y,e0,e1): why='new facility ID next door'
        R.append((s,F.name[s],F.st[s],big1[s],y,n0,n1,e0,e1,n1/AV[y]<=.5*n0/AV[y-1],big,gone,not e1>=.9*e0,why))
p=pd.DataFrame(R,columns='id name st c y n0 n1 e0 e1 cold big gone ten why'.split()); p['amb']=p.why!=''
p['band']=pd.cut(p.n0,[19,39,99,999],labels=['a','b','c']).astype(str)
rd=lambda c,b:b[c].mean()-b[~c].mean()
def perm(c,b,grp,B,rng):
    o=rd(c,b); k=0; G=[g for g in grp if len(g)>1]
    for _ in range(B):
        z=b.copy()
        for g in G: z[g]=rng.permutation(z[g])
        k+=rd(c,z)>=o-1e-12
    return (k+1)/(B+1)
def test(p,lab,B=5000,seed=20261225):
    p=p.reset_index(drop=True); rng=np.random.default_rng(seed); c,b=p.cold.values.astype(bool),p.big.values.astype(bool); o=rd(c,b)
    p1=perm(c,b,p.groupby(['c','y']).indices.values(),B,rng); p2=perm(c,b,p.groupby(['c','band']).indices.values(),B,rng)
    G=list(p.groupby('id').indices.values()); bs=[]
    for _ in range(B):
        ix=np.concatenate([G[j] for j in rng.integers(0,len(G),len(G))]); cc=c[ix]
        if cc.any() and not cc.all(): bs.append(rd(cc,b[ix]))
    lo,hi=np.percentile(bs,[2.5,97.5])
    print(f'{lab}: site-years {len(p)} sites {p.id.nunique()} cold {c.sum()} | fall>=25%/stopped: cold {b[c].sum()}/{c.sum()}={b[c].mean():.3f}, other {b[~c].sum()}/{(~c).sum()}={b[~c].mean():.3f}, diff {o:+.3f} CI [{lo:+.3f},{hi:+.3f}] p(industry-year) {p1:.4f} p(industry x prior-heat band) {p2:.4f} | fall>=10%: {p.ten[c].mean():.3f} vs {p.ten[~c].mean():.3f}',flush=True)
    return o>=.15 and lo>0 and p1<.01 and p2<.01
def both(a,lab):
    print(f'{lab}: ambiguous endings set aside {a.amb.sum()} (cold {(a.amb&a.cold).sum()})',a.why[a.amb].value_counts().to_dict())
    ok1=test(a[~a.amb],lab+' PRIMARY'); w=a.copy(); w['big']=np.where(w.amb,~w.cold,w.big); ok2=test(w,lab+' WORST CASE for the claim')
    return ok1,ok2
if which=='disc': print(both(p,'discovery')); p.to_csv('out/panel_disc_v2.csv',index=False)
else:
    v1=F[F.nc.str[:4].isin(V1)]; D=v1[[fac_disc(i) for i in v1.index]]
    touch={s for s,g in f.groupby('site') if any(fac_disc(i) or (km(g.lat[i],g.lon[i],D)<4).any() for i in g.index)}
    p['unseen']=~p.id.isin(touch); p.to_csv('out/panel_hold.csv',index=False); a=p[p.unseen]
    if (a.cold&~a.amb).sum()<15: sys.exit('INCONCLUSIVE: fewer than 15 cold site-years')
    ok1,ok2=both(a,'unseen sites 2013-23')
    print('RESULT:','PASS' if ok1 and ok2 else 'FAIL','(primary',ok1,', worst case',ok2,')')
    z=a[~a.amb]; d=p[~p.unseen&(p.y>=2020)&~p.amb]
    for lab,q in {'sec unseen 2013-19':z[z.y<2020],'sec unseen 2020-23':z[z.y>=2020],'sec discovery-side sites 2020-23':d,**{'sec '+k:z[z.c==k] for k in('steel','cement','lime')}}.items():
        if q.cold.sum()>2: test(q,lab)
        else: print(lab,'site-years',len(q),'cold',q.cold.sum(),'too few')
