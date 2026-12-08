import sys
sys.path.insert(0,'scripts')
import pandas as pd,numpy as np
from lib import *
from p_poe import *
dates=pd.read_csv('out/report_dates_final.csv',dtype={'version':str},keep_default_na=False)
rows=[];cov=[]
for _,r in dates.iterrows():
    t=open(os.path.join(ROOT,'text',r.file),encoding='utf8',errors='ignore').read()
    tb=poe_table(t); tx=poe_text(t)
    got=False
    merged={}
    if tb:
        for p,d in tb.items(): merged[p]=dict(d,source='table')
    if tx:
        for p,d in tx.items():
            if p in merged:
                for k,v in d.items():
                    if merged[p].get(k) is None and v is not None: merged[p][k]=v
            else: merged[p]=dict(d,source='text')
    cov.append((r.sitrep,'table' if tb else ('text' if tx else 'none')))
    for p,d in merged.items():
        rows.append(dict(sitrep=r.sitrep,version=r.version,date=r.date,province=p,**d))
d=pd.DataFrame(rows); d.to_csv('out/poe_raw.csv',index=False)
c=pd.DataFrame(cov,columns=['sitrep','src']); print(c.src.value_counts().to_dict()); print('none:',c[c.src=='none'].sitrep.tolist())
for col in ['pct_screened','pct_handwash','pct_sensitised','completeness']:
    print(col,'range',d[col].min(),d[col].max(),'n',d[col].notna().sum())
print('travellers',d.travellers.describe()[['count','min','50%','max']].to_dict())
print(d[(d.pct_screened>100)|(d.pct_screened<20)][['sitrep','province','pct_screened']].head())
