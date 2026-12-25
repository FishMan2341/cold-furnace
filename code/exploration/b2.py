import pandas as pd,numpy as np
from scipy.stats import spearmanr
f=pd.read_parquet('out/fac_disc.parquet').set_index('id'); h=pd.read_parquet('out/heat_disc.parquet'); h['y']=h.night.dt.year
G={'3311':'steel','3312':'steel','3315':'steel','3273':'cement','3274':'lime','3313':'nonfer','3314':'nonfer','3272':'glass','3241':'refin'}
f['c']=f.naics.astype(str).str[:4].map(G); f=f[f.c.notna()]
def panel(r=1.5,minn=20,metric='n'):
    s=h[(h.d<=r)&h.id.isin(f.index)]
    x=s.groupby(['id','night']).frp.sum().reset_index(); x['y']=x.night.dt.year
    n=x.groupby(['id','y']).size().unstack(fill_value=0).reindex(columns=range(2012,2020),fill_value=0)
    m=n if metric=='n' else x.groupby(['id','y']).frp.sum().unstack(fill_value=0).reindex(columns=range(2012,2020),fill_value=0)
    R=[]
    for i in n.index:
        for y in range(2013,2020):
            if n.at[i,y-1]>=minn: R.append((i,f.c[i],y,m.at[i,y-1],m.at[i,y],f.at[i,f'e{y-1}'],f.at[i,f'e{y}'],f.at[i,f'e{y-2}'] if y>2013 else np.nan))
    p=pd.DataFrame(R,columns='id c y n0 n1 e0 e1 em'.split()); p=p[p.e0>0]
    p['gone']=~(p.e1>0); p['dh']=np.log((p.n1+1)/(p.n0+1)); p['de']=np.log(p.e1.where(p.e1>0)/p.e0); p['lag']=np.log(p.e0/p.em)
    return p
if __name__=='__main__':
    for r in (1,1.5,2):
        for mn in (10,20,40):
            for me in ('n','frp'):
                p=panel(r,mn,me); q=p[~p.gone]; o=[]
                for c in ['steel','cement','lime','nonfer','glass','refin']:
                    z=q[q.c==c]; o.append(f'{c}:{len(z)}/{z.id.nunique()} {spearmanr(z.dh,z.de)[0]:+.2f}' if len(z)>9 else f'{c}:{len(z)}')
                print(r,mn,me,' | '.join(o),'gone',p.gone.sum())
    p=panel(); p=p[p.c.isin(['steel','cement','lime'])]; q=p[~p.gone].copy()
    print('lag baseline',{c:round(spearmanr(z.lag,z.de,nan_policy='omit')[0],2) for c,z in q.groupby('c')})
    q['dhr']=q.dh-q.groupby(['c','y']).dh.transform('median'); q['der']=q.de-q.groupby(['c','y']).de.transform('median')
    print('within cat-year',{c:round(spearmanr(z.dhr,z.der)[0],2) for c,z in q.groupby('c')})
    p['big']=p.gone|(p.de<np.log(.75))
    for lo,hi in [(-9,np.log(.5)),(np.log(.5),np.log(.75)),(np.log(.75),0),(0,9)]:
        z=p[(p.dh>lo)&(p.dh<=hi)]; print(f'{np.exp(lo):.2f}-{np.exp(hi):.2f}',len(z),z.id.nunique(),'P(fall>=25% or gone)',round(z.big.mean(),3),'med de',round(z.de.median(),3))
    print(p[(p.dh<np.log(.6))].join(f[['name','st']],on='id')[['name','st','c','y','n0','n1','e0','e1']].to_string())
