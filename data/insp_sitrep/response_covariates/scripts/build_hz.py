import sys,re
sys.path.insert(0,'scripts')
import pandas as pd,numpy as np
from lib import *
idx=pd.read_csv('out/report_index.csv',dtype=str).fillna('')
idx['n']=idx.sitrep.astype(int)
idx['date']=pd.to_datetime(idx.report_date.replace('',np.nan))
# duplicated dates: earlier report takes header date / minus 1 day
idx=idx.sort_values(['n','version']).reset_index(drop=True)
for i in range(len(idx)-1):
    if pd.notna(idx.date[i]) and idx.date[i]==idx.date[i+1] and idx.n[i]!=idx.n[i+1]:
        hd=pd.to_datetime(idx.header_date[i]) if idx.header_date[i] else None
        idx.loc[i,'date']=hd if (hd is not None and hd<idx.date[i]) else idx.date[i]-pd.Timedelta(days=1)
idx.loc[idx.n==121,'date']=pd.Timestamp('2026-09-12')   # header date (report-date field not machine readable)
idx.loc[idx.n==11,'date']=pd.Timestamp('2026-05-25')   # OCR report: date line unreadable; falls between SitRep 10 (24 May) and 12 (26 May)
has_v2=set(idx[idx.version=='_v2'].n)
idx=idx[~((idx.version=='')&idx.n.isin(has_v2))]       # SitRep 12: v2 supersedes the scanned v1
idx.to_csv('out/report_dates_final.csv',index=False)
d=pd.read_csv('out/t2_raw.csv',keep_default_na=False,na_values=['']); d['version']=d.version.fillna(''); d['name']=d['name'].astype(str)
d=d.merge(idx[['sitrep','version','date']].assign(sitrep=lambda x:x.sitrep.astype(int)),on=['sitrep','version'],how='left')
d['is_prov']=d.is_prov.astype(bool); d['is_total']=d.is_total.astype(bool)
# names
def clean(n):
    k=key(n)
    m={'gety':'Gethy','gethy':'Gethy','nia nia':'Nia-Nia','makiso kisangani':'Makiso-Kisangani','makisokisangani':'Makiso-Kisangani','wanie rukula':'Wanie-Rukula','wanierukula':'Wanie-Rukula','miti murhesa':'Miti-Murhesa','boma mangbetu':'Boma Mangbetu','haut uele mangbetu':'Boma Mangbetu','boma':'Boma Mangbetu','bambu mines':'Bambu','nai nia':'Nia-Nia','nan':'UNALLOCATED','na':'UNALLOCATED','province':None,'non identifiees':'UNALLOCATED','autres zones non encore identifiees':'UNALLOCATED','a ventiler':'UNALLOCATED','autres zs':'UNALLOCATED','autres zones':'UNALLOCATED'}
    if k in m: return m[k]
    if k.startswith('autres') or k.startswith('non ident') or k.startswith('a ventiler') or 'ventil' in k: return 'UNALLOCATED'
    return n.strip()
hz=d[~d.is_prov&~d.is_total].copy()
hz['health_zone']=hz.name.map(clean)
hz=hz[hz.health_zone.notna()]
hz['province']=hz.province.replace({'Haut-Uele':'Haut-Uele'})
# corrections for hz-in-province attribution
hz.loc[hz.health_zone=='Boma Mangbetu','province']='Haut-Uele'
for c in ['new_cases','deaths_comm','deaths_cte','deaths_total']: hz[c]=hz[c]
# QA
hz['qa_cfr']=np.where((hz.cases_cum>0)&hz.cfr.notna(), (hz.cfr-100*hz.deaths_cum/hz.cases_cum).abs()<1.5, True)
hz['qa_total']=np.where(hz.deaths_total.notna(), (hz.deaths_total.fillna(0)-(hz.deaths_comm.fillna(0)+hz.deaths_cte.fillna(0))).abs()<0.5, True)
hz['qa_ok']=hz.qa_cfr&hz.qa_total
hz.to_csv('out/t2_hz_clean.csv',index=False)
print('rows',len(hz),'qa fail',(~hz.qa_ok).sum()); print(hz[~hz.qa_ok].groupby('sitrep').size().to_dict())
print(sorted(hz.health_zone.unique()))
# duplicates (HZ appearing twice in a report?)
dp=hz[hz.duplicated(['sitrep','version','health_zone','province'],keep=False)]
print('dups',len(dp)); print(dp[['sitrep','province','health_zone','cases_cum']].head(10).to_string())

pv=d[d.is_prov&~d.is_total].copy()
pv['province']=pv.province
pv.to_csv('out/t2_prov_clean.csv',index=False)
