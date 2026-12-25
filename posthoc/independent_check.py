"""AFTER THE FACT. Recomputes the headline without importing or reading anything the frozen code wrote.
Different route: raw CSV + workbook -> haversine distance, UTC date minus one day as the night, networkx-free merging. Own split hash."""
import pandas as pd,numpy as np,hashlib,glob
w=pd.read_excel('raw_disc/ghg/ghgp_data_by_year_2023.xlsx',sheet_name='Direct Point Emitters',header=3)
Y=list(range(2012,2024)); w=w.rename(columns={f'{y} Total reported direct emissions':y for y in Y})
n6=w['Primary NAICS Code'].fillna(0).astype(int).astype(str)
steel=n6.str.startswith(('3311','3312','33151')); keep=steel|n6.isin(['327310','327410'])
w['grp']=np.where(steel,'steel',np.where(n6=='327310','cement','lime'))
half=lambda i:int(hashlib.sha256(f'sensors-split-v1|fac{i}'.encode()).hexdigest(),16)%2==0
def hav(a,b,c,d):
    a,b,c,d=map(np.radians,(a,b,c,d)); return 12742*np.arcsin(np.sqrt(np.sin((c-a)/2)**2+np.cos(a)*np.cos(c)*np.sin((d-b)/2)**2))
out=w.State.isin(['AK','HI','PR','GU','VI']); w['disc']=w['Facility Id'].map(half)
old=w[n6.str[:4].isin(['3311','3312','3315','3273','3274'])&w.disc&~out]
q=w[keep&~out&w.Latitude.notna()].reset_index(drop=True); D=hav(q.Latitude.values[:,None],q.Longitude.values[:,None],q.Latitude.values,q.Longitude.values)
lab=np.arange(len(q))
while True:
    new=np.array([lab[D[i]<3].min() for i in range(len(q))])
    if (new==lab).all(): break
    lab=new
q['site']=lab; nd=np.array([hav(a,b,old.Latitude.values,old.Longitude.values).min() for a,b in zip(q.Latitude,q.Longitude)])
q['bad']=q.disc|(nd<4); q=q[~q.groupby('site').bad.transform('any')]
night={}
for f in sorted(glob.glob('raw_disc/firms/*.csv')+glob.glob('raw_sealed/firms/*.csv')):
    v=pd.read_csv(f,usecols=['latitude','longitude','acq_date','acq_time','daynight']); v=v[v.daynight=='N']; dt=pd.to_datetime(v.acq_date).values
    la,lo=v.latitude.values,v.longitude.values
    for s,a,b in zip(q.site,q.Latitude,q.Longitude):
        k=np.flatnonzero((abs(la-a)<.02)&(abs(lo-b)<.03)); k=k[hav(a,b,la[k],lo[k])<=1.5]
        for d in np.unique(dt[k]): night.setdefault(s,set()).add(pd.Timestamp(d)-pd.Timedelta(days=1))
miss={2012:23,2019:1,2021:1,2022:16,2023:3}; R=[]
for s,g in q.groupby('site'):
    c=pd.Series([d.year for d in night.get(s,())],dtype=int).value_counts(); e=g[Y].sum(min_count=1)
    for y in Y[1:]:
        a,b=c.get(y-1,0),c.get(y,0)
        if a>=20 and e[y-1]>0:
            r=lambda z:(366 if z%4==0 else 365)-miss.get(z,0); R.append((g['Facility Name'].iloc[0],y,b/r(y)<=.5*a/r(y-1),not e[y]>=.75*e[y-1]))
t=pd.DataFrame(R,columns='name y cold fall'.split()); c=t.cold
print(f'independent: site-years {len(t)}, cold {c.sum()}, falls among cold {t.fall[c].sum()} ({t.fall[c].mean():.3f}), among others {t.fall[~c].sum()}/{(~c).sum()} ({t.fall[~c].mean():.3f}), difference {t.fall[c].mean()-t.fall[~c].mean():+.3f}')
