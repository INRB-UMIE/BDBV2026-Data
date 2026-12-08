import sys,csv,re
sys.path.insert(0,'scripts')
from lib import *
from t2 import parse_t2,COLS
idx=load_index()
rows=[];bad=[]
for r in idx:
    f=os.path.join(ROOT,'text',r['file'])
    t=open(f,encoding='utf8',errors='ignore').read()
    try: res=parse_t2(t)
    except Exception as e: res=None; print('ERR',r['sitrep'],e)
    if not res: bad.append(r['sitrep']); continue
    # consistency: sum of HZ new vs province
    for x in res:
        rows.append(dict(sitrep=r['sitrep'],version=r['version'],report_date=r['report_date'],**{k:x.get(k) for k in ['province','name','is_prov','is_total']+COLS}))
print('no table / unparsed:',bad)
with open('out/t2_raw.csv','w',newline='') as o:
    w=csv.DictWriter(o,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(len(rows),'rows')
