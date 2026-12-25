"""AFTER THE FACT, descriptive. Reads the saved holdout panel."""
import pandas as pd,numpy as np
pd.set_option('display.width',250); p=pd.read_csv('out/panel_hold.csv'); a=p[p.unseen].reset_index(drop=True); F=pd.read_parquet('out/fac_hold.parquet').set_index('id')
rng=np.random.default_rng(7)
def line(q,l): 
    c,b=q.cold,q.big; print(f'{l:14s} flagged {c.sum():3d} hits {(c&b).sum():3d} false alarms {(c&~b).sum():3d} precision {(c&b).sum()/max(c.sum(),1):.2f} | falls {b.sum():3d} missed {(b&~c).sum():3d} caught {(c&b).sum()/b.sum():.2f} | false-alarm rate {(c&~b).sum()/(~b).sum():.3f}')
line(a,'all')
for k,q in a.groupby('c'): line(q,k)
line(a[a.y<2020],'2013-19'); line(a[a.y>=2020],'2020-23'); print('reports missing altogether among falls:',a.gone.sum(),'sites with a hit:',a[a.cold&a.big].id.nunique())
G=list(a.groupby('id').indices.values()); c,b=a.cold.values,a.big.values; o=c&~b; pr=[];rc=[]
for _ in range(4000):
    ix=np.concatenate([G[j] for j in rng.integers(0,len(G),len(G))]); C,Bb=c[ix],b[ix]
    if C.any(): pr.append(Bb[C].mean()); rc.append(C[Bb].mean())
print('95% site bootstrap: precision',np.percentile(pr,[2.5,97.5]).round(2),'caught',np.percentile(rc,[2.5,97.5]).round(2))
# baselines, on site-years where all are defined
full=p.set_index(['id','y']); a['lag']=[np.nan]*len(a)
E=p.drop_duplicates(['id','y']).set_index(['id','y']).e1; E0=p.drop_duplicates(['id','y']).set_index(['id','y']).e0
a['lag']=[np.log(E0.get((i,y),np.nan)/E0.get((i,y-1),np.nan)) for i,y in zip(a.id,a.y)]
a['heat']=np.log((a.n1+1)/(a.n0+1)); de=np.log(p.e1.where(p.e1>0)/p.e0); 
p['de']=de; ind=p.drop_duplicates(['id','y'])
a['ind']=[ind.de[(ind.c==c)&(ind.y==y)&(ind.id!=i)].median() for i,c,y in zip(a.id,a.c,a.y)]
a['indheat']=a.heat-a.groupby(['c','y']).heat.transform('median')
def auc(s,y): 
    k=s.notna(); s,y=s[k],y[k].astype(bool); r=s.rank(); m=y.sum(); return (r[y].sum()-m*(m+1)/2)/(m*(len(y)-m)),len(y),m
print('AUC (1 = perfect, .5 = chance), n, falls')
for l,s in {'heat change':-a.heat,'heat net of industry-year median':-a.indheat,"last year's emissions change (fell = risk)":-a.lag,"last year's change reversed":a.lag,'industry-wide change that year (hindsight)':-a.ind,'smaller plant':-a.e0,'few prior hot nights':-a.n0}.items(): print(f'  {l:44s}',*[round(float(x),3) for x in auc(s,a.big)])
z=a[a.lag.notna()]; k=int(z.cold.sum())
print(f'same number of flags ({k}) on the {len(z)} site-years with a prior change, falls {z.big.sum()}:')
print('  heat rule hits',(z.cold&z.big).sum())
for l,s in {"biggest falls last year":z.lag,"biggest rises last year":-z.lag,'worst industry-years (hindsight)':z.ind,'smallest plants':z.e0}.items(): print('  ',l,z.big[s.rank(method='first')<=k].sum())
for l,m in {'emissions fell >=25% last year':z.lag<=np.log(.75),'industry fell >=5% (hindsight)':z.ind<=np.log(.95)}.items(): print(f'   rule "{l}": flags {m.sum()}, hits {(m&z.big).sum()}, others {z.big[~m].mean():.3f}')
import statsmodels.api as sm
X=z.assign(cold=z.cold.astype(float),ln0=np.log(z.n0),le0=np.log(z.e0))[['cold','lag','ind','ln0','le0']]; m=sm.OLS(z.big.astype(float),sm.add_constant(X)).fit(cov_type='cluster',cov_kwds={'groups':z.id}); print('linear model, cold coefficient with lag, industry, prior heat, size:',round(m.params['cold'],3),'CI',m.conf_int().loc['cold'].round(3).tolist())
r=a.cold&a.big; print('leave one site out, lowest difference:',round(min((lambda q:q.big[q.cold].mean()-q.big[~q.cold].mean())(a[a.id!=i]) for i in a.id[r].unique()),3))
a['city']=a.id.map(F.st); print(a[a.cold|a.big].sort_values(['cold','big','y'],ascending=False)[['name','id','st','c','y','n0','n1','e0','e1','cold','big']].round(0).to_string())
