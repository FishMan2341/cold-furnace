import sys; sys.path.insert(0,'code')
from b2 import *
rng=np.random.default_rng(1)
def auc(s,y):
    k=s.notna(); s,y=s[k],y[k]; r=s.rank(); a=y.sum(); return round((r[y].sum()-a*(a+1)/2)/(a*(len(y)-a)),3),int(a),len(y)
K=['steel','cement','lime']
def prep(r=1.5,mn=20,me='n',cut=.75):
    p=panel(r,mn,me); p=p[p.c.isin(K)].reset_index(drop=True); p['big']=p.gone|(p.de<np.log(cut)); return p
def rd(p,t=.5):
    a=(p.n1<=t*p.n0); return p.big[a].mean(),p.big[~a].mean(),a.sum(),p.big[a].sum()
def boot(p,t=.5,B=2000):
    g=[x for _,x in p.groupby('id')]; o=[]
    for _ in range(B):
        q=pd.concat([g[i] for i in rng.integers(0,len(g),len(g))]); u,v,*_=rd(q,t); o.append(u-v)
    return np.percentile(o,[2.5,97.5]).round(3)
p=prep(); print('primary',np.round(rd(p),3),boot(p))
for r in (1,1.5,2):
  for mn in (10,20,40):
    for t in (.4,.5,.6): print('r',r,'min',mn,'t',t,np.round(rd(prep(r,mn),t),3))
for cut in (.9,.8,.75,.6,.5): print('cut',cut,np.round(rd(prep(cut=cut)),3))
for c in K: print(c,np.round(rd(p[p.c==c]),3))
print('excl top site-events: drop facs w multiple hits')
hit=p[(p.n1<=.5*p.n0)&p.big]; print(hit.id.nunique(),'distinct facilities among hits')
p['nat']=p.groupby(['c','y']).dh.transform('median'); p['dhr']=p.dh-p.nat
p['ind']=p.groupby(['c','y']).de.transform(lambda s:s.median())
print('AUC heat',auc(-p.dh,p.big),'heat minus industry-year',auc(-p.dhr,p.big),'last yr change',auc(-p.lag,p.big),'momentum rev',auc(p.lag,p.big),'industry-yr median emis (hindsight)',auc(-p.ind,p.big),'size',auc(-p.e0,p.big),'n0',auc(-p.n0,p.big))
# placebo: next/prev year heat change
L=p.set_index(['id','y']).dh; 
for k in (-1,1):
    x=pd.Series([L.get((i,y+k),np.nan) for i,y in zip(p.id,p.y)],index=p.index); print('placebo heat change year',k,'spearman',round(spearmanr(x,p.de,nan_policy='omit')[0],3),'AUC',auc(-x,p.big))
# permutation within c-year
obs=np.subtract(*rd(p)[:2]); nul=[]
for _ in range(2000):
    q=p.copy(); q['big']=q.groupby(['c','y']).big.transform(lambda s:rng.permutation(s.values)); nul.append(np.subtract(*rd(q)[:2]))
print('perm p',(1+sum(np.array(nul)>=obs))/2001,'obs',obs.round(3))
# first-half only
s=h[(h.d<=1.5)&h.id.isin(p.id)].drop_duplicates(['id','night'])
for lab,mo in {'Jan-Jun':6,'Jan-Sep':9}.items():
    m=s[s.night.dt.month<=mo].groupby(['id','y']).size(); 
    a=pd.Series([m.get((i,y-1),0) for i,y in zip(p.id,p.y)],index=p.index); b=pd.Series([m.get((i,y),0) for i,y in zip(p.id,p.y)],index=p.index)
    k=a>=10; q=p[k].copy(); q['n0'],q['n1']=a[k],b[k]; print(lab,np.round(rd(q),3),'spearman',round(spearmanr(np.log((b+1)/(a+1))[k],p.de[k],nan_policy='omit')[0],3))
# share caught, collocation
print('recall',round(hit.shape[0]/p.big.sum(),3),'of',p.big.sum())
al=pd.read_parquet('out/fac_disc.parquet'); X=f.loc[p.id.unique()]
near=[i for i in X.index if ((np.hypot((al.lat-X.lat[i])*111.2,(al.lon-X.lon[i])*85)<4)&(al.id!=i)&(al[[f'e{y}' for y in range(2013,2019)]].max(axis=1)>25000)).any()]
print('isolated only',len(near),'dropped',np.round(rd(p[~p.id.isin(near)]),3))
import statsmodels.formula.api as smf
q=p[~p.gone].copy(); q['deC']=q.de.clip(-1.5,1.5); q['dhC']=q.dh.clip(-2,2); q['lagC']=q.lag.clip(-1.5,1.5)
m=smf.ols('deC~dhC+C(c):C(y)',q).fit(cov_type='cluster',cov_kwds={'groups':q.id}); print('elasticity',m.params['dhC'].round(3),m.bse['dhC'].round(3),'R2',round(m.rsquared,3),'R2 noheat',round(smf.ols('deC~C(c):C(y)',q).fit().rsquared,3))
