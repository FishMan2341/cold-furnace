"""Build monitor-day table for ONE split. usage: load_no2.py disc YEAR..."""
import sys,zipfile,pandas as pd,numpy as np
sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from split import DISC,HOLD
which=sys.argv[1]; years=sys.argv[2:]; keep={'disc':DISC,'hold':HOLD}[which]; raw={'disc':'raw_disc','hold':'raw_sealed'}[which]
C=['State Code','County Code','Site Num','POC','Date Local','Time Local','Sample Measurement','State Name']
for y in years:
    out=[]
    for ch in pd.read_csv(f'{raw}/hourly_42602_{y}.zip',usecols=C,chunksize=1_000_000,dtype={'State Code':str,'County Code':str,'Site Num':str}):
        out.append(ch[ch['State Name'].isin(keep)])
    d=pd.concat(out); d['site']=d['State Code']+d['County Code']+d['Site Num']
    d['h']=d['Time Local'].str[:2].astype(int)
    d['v']=d['Sample Measurement'].clip(lower=0)
    d=d.groupby(['State Name','site','Date Local','h'],as_index=False).v.mean()   # average POCs
    g=['State Name','site','Date Local']
    al=d.groupby(g).v.agg(day='mean',n='size')
    # hours are LOCAL STANDARD time; clock-hour windows applied after DST shift
    dt=pd.to_datetime(d['Date Local']); yr=int(y)
    def nth(m,n): 
        x=pd.Timestamp(yr,m,1); return x+pd.Timedelta(days=(6-x.dayofweek)%7+7*(n-1))
    dst=(dt>=nth(3,2))&(dt<nth(11,1))&(d['State Name']!='Hawaii')
    ck=d.h+dst.astype(int)
    for nm,(a,b) in {'am':(5,9),'mid':(10,15),'pm':(15,20)}.items():
        al[nm]=d[(ck>=a)&(ck<b)].groupby(g).v.agg(lambda s:s.mean() if len(s)>=(b-a)-1 else np.nan)
    al=al[al.n>=18].reset_index(); al.to_parquet(f'out/{which}_{y}.parquet'); print(y,len(al),al.site.nunique())
