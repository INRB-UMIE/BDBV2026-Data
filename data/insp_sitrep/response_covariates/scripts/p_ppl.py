import sys,re
sys.path.insert(0,'scripts')
import pandas as pd
from ptab import *
from lib import *
dates=pd.read_csv('out/report_dates_final.csv',dtype={'version':str},keep_default_na=False)
rows=[];cov=[]
for _,r in dates.iterrows():
    t=open(os.path.join(ROOT,'text',r.file),encoding='utf8',errors='ignore').read()
    if not re.search(r'PERSONNEL DE PREMIERE LIGNE|Personnel de premi[èe]re ligne \(PPL\) infect',t,re.I): continue
    got=0
    seen=set()
    # collect rows from every table header occurrence (tables continue after page breaks)
    for w in range(0,4):
        rr=read_rows(t,r'Zone de sant[ée]\s+Cas\s+confirm[ée]s',max_lines=26,stop_pat=r'^\s*Total',which=w)
        if rr is None: break
        for x in rr:
            nm=x['name'].strip()
            v=[a[0] for a in x['toks']]
            if re.match(r'^Total',nm,re.I) or len(v)<4: continue
            if re.match(r'^Autres',nm,re.I): continue
            k=(nm,tuple(v))
            if k in seen: continue
            seen.add(k)
            rows.append(dict(sitrep=r.sitrep,version=r.version,date=r.date,health_zone=nm,ppl_cases_cum=v[0],ppl_recovered=v[1],ppl_hospitalised=v[2],ppl_deaths=v[3]))
            got+=1
    cov.append((r.sitrep,got))
d=pd.DataFrame(rows); d.to_csv('out/ppl_raw.csv',index=False)
print(cov); print(d.health_zone.unique())
