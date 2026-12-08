import sys
sys.path.insert(0,'scripts')
import re
import pandas as pd,numpy as np
from lib import *
from p_alerts import *
dates=pd.read_csv('out/report_dates_final.csv',dtype={'version':str},keep_default_na=False)
rows=[];cov=[]
for _,r in dates.iterrows():
    t=open(os.path.join(ROOT,'text',r.file),encoding='utf8',errors='ignore').read()
    b=alerts_B(t); src='B'
    items=None
    if b:
        items=[]
        for p,d in b:
            v=lambda k:d.get(k)
            va=(v('valid_alive') or 0)+(v('valid_dead') or 0) if (v('valid_alive') is not None or v('valid_dead') is not None) else None
            inv=(v('invalid_alive') or 0)+(v('invalid_dead') or 0) if (v('invalid_alive') is not None or v('invalid_dead') is not None) else None
            tot=v('recv_total') if v('recv_total') is not None else ((v('recv_alive') or 0)+(v('recv_dead') or 0))
            items.append((p,dict(alerts_received=tot,alerts_received_deaths=v('recv_dead'),alerts_validated_suspect=va,alerts_validated_deaths=v('valid_dead'),alerts_invalidated=inv,suspects_investigated=v('suspects_investigated'),suspects_transferred_ct=v('suspects_transferred'))))
    else:
        a=alerts_A(t); src='A'
        if a:
            items=[]
            for p,d in alerts_A_norm(a):
                items.append((p,dict(alerts_received=d.get('recv_total'),alerts_investigated=d.get('alerts_investigated'),alerts_validated_suspect=d.get('validated_suspects'),alerts_validated_deaths=d.get('valid_dead'))))
    if not items:
        tt=re.sub(r'\s+',' ',t)
        m=re.search(r'(\d[\d ]*)\s+alertes?\s+(?:ont\s+[ée]t[ée]\s+)?(?:remont[ée]es|enregistr[ée]es|notifi[ée]es)[^.]{0,40}?(\d[\d ]*)\s*\(\s*([\d,.]+)\s*%\s*\)\s*investigu[ée]es?\s*(?:et|,)\s*(\d[\d ]*)\s*\(\s*([\d,.]+)\s*%\s*\)\s*valid[ée]es?',tt,re.I)
        if m:
            items=[('Total',dict(alerts_received=tonum(m.group(1)),alerts_investigated=tonum(m.group(2)),alerts_validated_suspect=tonum(m.group(4))))]; src='narrative'
    if not items: cov.append((r.sitrep,'none')); continue
    cov.append((r.sitrep,src))
    for p,d in items:
        rows.append(dict(sitrep=r.sitrep,version=r.version,date=r.date,province=p,layout=src,**d))
d=pd.DataFrame(rows); d.to_csv('out/alerts_raw.csv',index=False)
c=pd.DataFrame(cov,columns=['sitrep','src']); print(c.src.value_counts().to_dict()); print('none:',c[c.src=='none'].sitrep.tolist())
