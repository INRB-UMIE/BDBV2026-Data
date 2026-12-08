import sys
sys.path.insert(0,'scripts')
import pandas as pd
from lib import *
from p_contacts import *
dates=pd.read_csv('out/report_dates_final.csv',dtype={'version':str},keep_default_na=False)
rows=[]; cov=[]
for _,r in dates.iterrows():
    t=open(os.path.join(ROOT,'text',r.file),encoding='utf8',errors='ignore').read()
    tb=contacts_table(t); src='table'
    if not tb: tb=contacts_text(t); src='text'
    ban=contacts_banner(t)
    got=bool(tb)
    if tb:
        for p,a,b,c in tb:
            rows.append(dict(sitrep=r.sitrep,version=r.version,date=r.date,province=p,contacts_under_follow_up=a,contacts_seen=b,follow_up_rate_reported=c,source=src))
    if ban is not None and not (tb and any(x[0]=='Total' for x in tb)):
        rows.append(dict(sitrep=r.sitrep,version=r.version,date=r.date,province='Total',contacts_under_follow_up=None,contacts_seen=None,follow_up_rate_reported=ban,source='banner'))
        got=True
    cov.append((r.sitrep,src if tb else ('banner' if got else 'none')))
d=pd.DataFrame(rows); d.to_csv('out/contacts_raw.csv',index=False)
c=pd.DataFrame(cov,columns=['sitrep','src'])
print(c.src.value_counts().to_dict()); print('none:',c[c.src=='none'].sitrep.tolist())
