import pandas as pd,numpy as np
from scipy.stats import spearmanr
f=pd.read_parquet('out/fac_disc.parquet').set_index('id'); h=pd.read_parquet('out/heat_disc.parquet')
h['y']=h.night.dt.year
N=h[h.d<=1.5].drop_duplicates(['id','night']).groupby(['id','y']).size().unstack(fill_value=0)
N=N.reindex(columns=range(2012,2020),fill_value=0); mx=N.max(axis=1)
k=N[mx>=20].join(f[['name','st','naics','sub']]); print(len(k)); print(k.naics.astype(str).str[:4].value_counts().head(15))
g={'steel':['3311','3312','3315'],'cement':['3273'],'refin':['3241'],'chem':['3251'],'oilgas':['2111','4862','2212'],'metals':['3313','3314']}
rows=[]
for i in k.index:
    n4=str(k.naics[i])[:4]; c=next((a for a,b in g.items() if n4 in b),'other')
    for y in range(2013,2020):
        a,b=f.at[i,f'e{y-1}'],f.at[i,f'e{y}']
        rows.append((i,c,y,N.at[i,y-1],N.at[i,y],a,b))
p=pd.DataFrame(rows,columns='id c y n0 n1 e0 e1'.split()); p.to_parquet('out/panel_disc.parquet')
p=p[(p.n0>=20)&(p.e0>0)&p.e1.notna()&(p.e1>0)]
p['dh']=np.log((p.n1+1)/(p.n0+1)); p['de']=np.log(p.e1/p.e0)
for c,q in list(p.groupby('c'))+[('ALL',p)]: print(c,len(q),q.id.nunique(),'spearman',np.round(spearmanr(q.dh,q.de),3),'med|de|',round(q.de.abs().median(),3))
for lo,hi in [(-9,-1),(-1,-.5),(-.5,-.25),(-.25,.25),(.25,9)]:
    q=p[(p.dh>lo)&(p.dh<=hi)]; print(lo,hi,len(q),'med de',round(q.de.median(),3),'P(de<-20%)',round((q.de<np.log(.8)).mean(),3))
