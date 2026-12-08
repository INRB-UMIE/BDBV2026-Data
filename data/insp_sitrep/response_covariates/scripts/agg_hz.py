import sys
sys.path.insert(0,'scripts')
import pandas as pd,numpy as np
h=pd.read_csv('out/t2_hz_clean.csv',keep_default_na=False,na_values=[''],parse_dates=['date'])
rep=pd.read_csv('out/report_dates_final.csv',parse_dates=['date'])
h['version']=h.version.fillna('')
h=h[h.health_zone!='UNALLOCATED']
pv=pd.read_csv('out/t2_prov_clean.csv',keep_default_na=False,na_values=[''])
pv['version']=pv.version.fillna('')
hsum=h[h.health_zone!='UNALLOCATED'].groupby(['sitrep','version','province'])[['deaths_comm','deaths_cte','new_cases']].sum(min_count=1).reset_index()
chk=pv[['sitrep','version','province','deaths_comm','deaths_cte','new_cases']].merge(hsum,on=['sitrep','version','province'],how='left',suffixes=('_p','_h'))
chk['cte_unalloc']=(chk.deaths_cte_p.fillna(0)>0)&(chk.deaths_cte_h.fillna(0)<0.6*chk.deaths_cte_p.fillna(0))
chk['comm_unalloc']=(chk.deaths_comm_p.fillna(0)>0)&(chk.deaths_comm_h.fillna(0)<0.6*chk.deaths_comm_p.fillna(0))
chk.to_csv('out/qa_province_allocation.csv',index=False)
h=h.merge(chk[['sitrep','version','province','cte_unalloc','comm_unalloc']],on=['sitrep','version','province'],how='left')
h.loc[h.cte_unalloc.fillna(False),['deaths_cte','deaths_total']]=np.nan
h.loc[h.comm_unalloc.fillna(False),['deaths_comm','deaths_total']]=np.nan
h=h[h.qa_ok]                      # drop rows failing internal consistency (e.g. SitRep 80 layout corruption)
h['week_start']=h.date-pd.to_timedelta(h.date.dt.weekday,unit='D')
h['iso_week']=h.date.dt.isocalendar().week.astype(int)
# reports usable per week (any HZ row passing QA)
okrep=h.groupby(['sitrep','version','date','week_start']).size().reset_index()
nrep=okrep.groupby('week_start').size().rename('n_reports').reset_index()
# daily-column era: reports that actually carry the death-location columns
daily=h[h.deaths_comm.notna()|h.deaths_cte.notna()|h.new_cases.notna()]
nrep_d=daily.groupby(['sitrep','version','week_start']).size().reset_index().groupby('week_start').size().rename('n_reports_daily_cols').reset_index()
# zero-fill daily columns where HZ row exists in a report that has the daily columns
has=daily[['sitrep','version']].drop_duplicates().assign(_d=1)
h=h.merge(has,on=['sitrep','version'],how='left')
h['cte_unalloc']=h.cte_unalloc.fillna(False).astype(bool); h['comm_unalloc']=h.comm_unalloc.fillna(False).astype(bool)
fillmask={'new_cases':h._d.eq(1),'deaths_comm':h._d.eq(1)&~h.comm_unalloc,'deaths_cte':h._d.eq(1)&~h.cte_unalloc,'deaths_total':h._d.eq(1)&~h.cte_unalloc&~h.comm_unalloc}
for c,m in fillmask.items():
    h.loc[m,c]=h.loc[m,c].fillna(0)
h['_dn']=h._d.eq(1).astype(int)
h['_cte_ok']=(h._d.eq(1)&h.deaths_cte.notna()).astype(int)
h['_comm_ok']=(h._d.eq(1)&h.deaths_comm.notna()).astype(int)
g=h.sort_values('date').groupby(['province','health_zone','week_start'])
wk=g.agg(iso_week=('iso_week','first'),
         new_cases_swab=('new_cases','sum'),
         deaths_community=('deaths_comm','sum'),deaths_cte=('deaths_cte','sum'),deaths_total_reported=('deaths_total','sum'),
         cum_cases_end=('cases_cum','last'),cum_deaths_end=('deaths_cum','last'),
         n_rows_daily=('_dn','sum'),n_cte_ok=('_cte_ok','sum'),n_comm_ok=('_comm_ok','sum'),
         last_report_date=('date','max')).reset_index()
# sums over reports w/o daily columns are NaN-> sum gives 0; set NA when week has no daily-col report
wk=wk.merge(nrep,on='week_start',how='left').merge(nrep_d,on='week_start',how='left')
wk['n_reports_daily_cols']=wk.n_reports_daily_cols.fillna(0).astype(int)
for c in ['new_cases_swab','deaths_community','deaths_cte','deaths_total_reported']:
    wk.loc[wk.n_reports_daily_cols==0,c]=np.nan
wk.loc[wk.n_cte_ok<wk.n_rows_daily,['deaths_cte','deaths_total_reported']]=np.nan
wk.loc[wk.n_comm_ok<wk.n_rows_daily,['deaths_community','deaths_total_reported']]=np.nan
den=wk.deaths_community+wk.deaths_cte
wk['prop_deaths_community']=np.where(den>0,wk.deaths_community/den,np.nan)
wk['cfr_cumulative']=np.where(wk.cum_cases_end>0,wk.cum_deaths_end/wk.cum_cases_end,np.nan)
wk=wk.drop(columns=['n_cte_ok','n_comm_ok'])
wk.to_csv('out/hz_week_all.csv',index=False)
print(wk.shape, wk.week_start.min(), wk.week_start.max(), wk.health_zone.nunique())
print(wk.groupby('week_start').agg(n=('health_zone','size'),nrep=('n_reports','first'),nd=('n_reports_daily_cols','first')).T.to_string())
