import pandas as pd,numpy as np
from pandas.tseries.holiday import USFederalHolidayCalendar as H
S=pd.read_csv('raw_disc/aqs_sites.zip',dtype=str); S['site']=S['State Code']+S['County Code']+S['Site Number']
S=S[['site','Location Setting','CBSA Name','Land Use']]
d=pd.concat([pd.read_parquet(f'out/disc_{y}.parquet') for y in (2016,2017,2018,2019,2022,2023)]).merge(S,on='site',how='left')
d['dt']=pd.to_datetime(d['Date Local']); d['dow']=d.dt.dt.dayofweek; d['wk']=d.dt-pd.to_timedelta(d.dow,unit='D')
hol=H().holidays('2015-12-01','2026-12-31'); bad=set(hol-pd.to_timedelta(hol.dayofweek,unit='D'))
d=d[~d.wk.isin(bad)&~((d.dt.dt.month==12)&(d.dt.dt.day>=20))]
u=d[d['Location Setting'].isin(['URBAN AND CENTER CITY','SUBURBAN'])]
print(u.site.nunique(),'sites',u['CBSA Name'].nunique(),'cbsa')
rng=np.random.default_rng(0)
for m in ['day','am','mid','pm']:
    x=u.assign(l=np.log(u[m]+1)); p=x.pivot_table(index=['CBSA Name','site','wk'],columns='dow',values='l')
    b=p[[1,2,3]].mean(axis=1,skipna=False)
    for nm,c in {'Mon':[0],'Fri':[4],'Sat':[5],'Sun':[6]}.items():
        q=(p[c].mean(axis=1)-b).dropna().rename('q').reset_index()
        q['post']=q.wk.dt.year>=2022
        # sites present both eras
        ok=q.groupby('site').post.nunique(); q=q[q.site.isin(ok[ok==2].index)]
        w=q.groupby(['CBSA Name','wk','post']).q.mean().groupby(['wk','post']).mean().reset_index()
        a=w[~w.post].q; z=w[w.post].q
        se=np.sqrt(a.var()/len(a)+z.var()/len(z))
        yr=w.groupby(w.wk.dt.year).q.mean().round(3).to_dict()
        print(m,nm,f'pre {a.mean():+.3f} post {z.mean():+.3f} diff {z.mean()-a.mean():+.3f} se {se:.3f} nwk {len(a)},{len(z)}',yr)
