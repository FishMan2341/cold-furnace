"""Facility-year heat panel. usage: build_heat.py disc|hold  (disc: disc facilities, 2012-2019 only)"""
import sys,pandas as pd,numpy as np,warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from split import fac_disc
from scipy.spatial import cKDTree
which=sys.argv[1]; years=range(2012,2020) if which=='disc' else range(2012,2024)
f=pd.read_excel('raw_disc/ghg/ghgp_data_by_year_2023.xlsx',sheet_name=0,header=3)
f=f.rename(columns={'Facility Id':'id','Facility Name':'name','State':'st','Latitude':'lat','Longitude':'lon','Primary NAICS Code':'naics','Latest Reported Industry Type (subparts)':'sub'})
f=f.rename(columns={f'{y} Total reported direct emissions':f'e{y}' for y in range(2011,2024)})
if which=='disc': f=f[f.id.map(fac_disc)]
f=f[['id','name','st','lat','lon','naics','sub']+[f'e{y}' for y in years]].dropna(subset=['lat','lon']).reset_index(drop=True)
f=f[~f.st.isin(['AK','HI','PR','GU','VI'])].reset_index(drop=True)
xy=lambda la,lo:np.c_[la*111.2,lo*111.2*np.cos(np.radians(la))]   # pairwise local metric handled below
R=2.0; rows=[]
for y in years:
    v=pd.read_csv(f'{"raw_disc/firms" if y<2020 else "raw_sealed/firms"}/{y}.csv',usecols=['latitude','longitude','acq_date','acq_time','frp','daynight','type','bright_ti4','scan'])
    v=v[(v.daynight=='N')&v.latitude.between(24,50)]
    # night label by local solar evening: shift UTC by lon
    t=pd.to_datetime(v.acq_date)+pd.to_timedelta(v.acq_time//100,unit='h')+pd.to_timedelta(v.longitude/15-12,unit='h'); v['night']=t.dt.normalize()
    for band in range(24,50):
        fb=f[(f.lat>=band)&(f.lat<band+1)]
        if not len(fb): continue
        vb=v[v.latitude.between(band-.05,band+1.05)]; c=np.cos(np.radians(band+.5))
        if not len(vb): continue
        T=cKDTree(np.c_[vb.latitude*111.2,vb.longitude*111.2*c]); q=T.query_ball_point(np.c_[fb.lat*111.2,fb.lon*111.2*c],R)
        for i,ix in zip(fb.index,q):
            if ix:
                s=vb.iloc[ix].copy(); s['id']=f.id[i]
                dx=(s.longitude-f.lon[i])*111.2*np.cos(np.radians(f.lat[i])); dy=(s.latitude-f.lat[i])*111.2
                s['d']=np.hypot(dx,dy); rows.append(s[['id','night','frp','type','bright_ti4','scan','d']])
    print(y,len(v),sum(map(len,rows)),flush=True)
pd.concat(rows).to_parquet(f'out/heat_{which}.parquet'); f.to_parquet(f'out/fac_{which}.parquet')
