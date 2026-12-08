import sys,os
sys.path.insert(0,'scripts')
import pandas as pd,numpy as np
OUT='covariates'
def wk(df,col='date'):
    d=pd.to_datetime(df[col]); df=df.copy()
    df['week_start']=(d-pd.to_timedelta(d.dt.weekday,unit='D')).dt.strftime('%Y-%m-%d')
    df['iso_week']=d.dt.isocalendar().week.astype(int)
    return df
def rd(f): 
    d=pd.read_csv(f,keep_default_na=False,na_values=['']); 
    if 'version' in d: d['version']=d.version.fillna('')
    return d
def one_per_report(df,keys,cols):
    return df.groupby(keys,as_index=False)[cols].first()
def save(df,name):
    df.to_csv(f'{OUT}/{name}.csv',index=False); print(f'{name:48s} rows={len(df):5d}  cols={len(df.columns)}')
idx=pd.read_csv('out/report_dates_final.csv',dtype=str).fillna('')
# =================== HEALTH-ZONE LEVEL ===================
hz=pd.read_csv('out/hz_week_all.csv')
hz=hz.rename(columns={'n_reports':'n_reports_week'})
hzc=hz[['province','health_zone','week_start','iso_week','n_reports_week','n_rows_daily','new_cases_swab','deaths_community','deaths_cte','deaths_total_reported','prop_deaths_community']].copy()
hzc=hzc[hzc.n_rows_daily>0]
save(hzc,'hz_week_community_death_share')
save(hz[['province','health_zone','week_start','iso_week','n_reports_week','cum_cases_end','cum_deaths_end','cfr_cumulative']],'hz_week_cumulative_cfr')
# PPL
ppl=rd('out/ppl_raw.csv'); ppl=wk(ppl)
ppl['health_zone']=ppl.health_zone.replace({'Gety':'Gethy'})
ppl=ppl.sort_values('date').groupby(['health_zone','week_start','iso_week'],as_index=False).agg(ppl_cases_cumulative=('ppl_cases_cum','last'),ppl_recovered=('ppl_recovered','last'),ppl_hospitalised=('ppl_hospitalised','last'),ppl_deaths=('ppl_deaths','last'),last_report_date=('date','max'))
ppl.insert(0,'province','Ituri')
save(ppl,'hz_week_health_worker_infections')
# events (HZ-level + province-level)
ev=rd('out/events_raw.csv'); ev=wk(ev)
ev['event']=ev.event.replace({'contact_followup_gap_report':'contact_followup_gap'})
evh=ev[ev.health_zone.notna()].groupby(['health_zone','week_start','iso_week','event']).sitrep.nunique().unstack('event',fill_value=0).add_prefix('n_reports_').reset_index()
pm=hz.drop_duplicates('health_zone').set_index('health_zone').province
evh.insert(0,'province',evh.health_zone.map(pm))
save(evh,'hz_week_response_event_mentions')
evp=ev[ev.health_zone.isna()].groupby(['province','week_start','iso_week','event']).sitrep.nunique().unstack('event',fill_value=0).add_prefix('n_reports_').reset_index()
save(evp,'province_week_response_event_mentions')
first=ev[ev.health_zone.notna()&ev.event.isin(['lab_opening','treatment_centre_opening','vaccination_start'])].sort_values('date').groupby(['health_zone','event']).agg(first_mention_date=('date','min'),n_reports=('sitrep','nunique'),example=('sentence','first')).reset_index()
first.insert(0,'province',first.health_zone.map(pm))
save(first,'hz_static_first_mention_lab_treatment_vaccination')
# =================== PROVINCE LEVEL ===================
# contacts
c=rd('out/contacts_raw.csv'); c=wk(c)
c['province']=c.province.replace({'Total':'NATIONAL'})
c=c.drop_duplicates(['sitrep','version','province'])
g=c.groupby(['province','week_start','iso_week'])
cw=g.agg(n_reports=('sitrep','nunique'),contacts_under_follow_up_mean=('contacts_under_follow_up','mean'),contacts_seen_mean=('contacts_seen','mean'),
         followup_rate_reported_mean=('follow_up_rate_reported','mean')).reset_index()
cw['followup_rate_weighted']=cw.contacts_seen_mean/cw.contacts_under_follow_up_mean
cw=cw[cw.followup_rate_weighted.le(1.0001)|cw.followup_rate_weighted.isna()]
save(cw,'province_week_contact_followup')
# alerts
a=rd('out/alerts_raw.csv'); a=wk(a); a['province']=a.province.replace({'Total':'NATIONAL'})
a=a.drop_duplicates(['sitrep','version','province'])
num=['alerts_received','alerts_received_deaths','alerts_validated_suspect','alerts_validated_deaths','alerts_invalidated','alerts_investigated','suspects_investigated','suspects_transferred_ct']
for n in num:
    if n not in a: a[n]=np.nan
aw=a.groupby(['province','week_start','iso_week'])[num].sum(min_count=1).reset_index()
aw=aw.merge(a.groupby(['province','week_start']).sitrep.nunique().rename('n_reports').reset_index(),on=['province','week_start'])
aw['prop_alerts_validated_suspect']=aw.alerts_validated_suspect/aw.alerts_received
aw['prop_alerts_death_reports']=aw.alerts_received_deaths/aw.alerts_received
aw['prop_suspects_transferred_ct']=aw.suspects_transferred_ct/aw.suspects_investigated
for c_ in ['prop_alerts_validated_suspect','prop_suspects_transferred_ct']: aw.loc[aw[c_]>1,c_]=np.nan  # >1 = mismatched denominators
aw['alerts_received_per_report']=aw.alerts_received/aw.n_reports
save(aw,'province_week_alert_surveillance')
# PoE
p=rd('out/poe_raw.csv'); p=wk(p)
p.loc[p.travellers>5e5,'travellers']=np.nan
p['province']=p.province.replace({'Total':'NATIONAL'}); p=p.drop_duplicates(['sitrep','version','province'])
def wmean(x,w):
    m=x.notna()&w.notna()
    return np.average(x[m],weights=w[m]) if m.any() and w[m].sum()>0 else (x.mean() if x.notna().any() else np.nan)
rows=[]
for (pv,w,iw),gg in p.groupby(['province','week_start','iso_week']):
    rows.append(dict(province=pv,week_start=w,iso_week=iw,n_reports=gg.sitrep.nunique(),travellers_per_report_day=gg.travellers.mean(),
      pct_travellers_screened=wmean(gg.pct_screened,gg.travellers),pct_travellers_handwashing=wmean(gg.pct_handwash,gg.travellers),pct_travellers_sensitised=wmean(gg.pct_sensitised,gg.travellers),
      poe_reporting_completeness_pct=gg.completeness.mean()))
save(pd.DataFrame(rows),'province_week_poe_poc_screening')
# narrative-derived
n=rd('out/narr_raw.csv'); n=wk(n)
n.loc[n.lab_positivity_pct>100,'lab_positivity_pct']=np.nan
n.loc[n.lab_samples>5000,'lab_samples']=np.nan
n.loc[(n.bed_occupancy_pct>300),'bed_occupancy_pct']=np.nan
metrics=[c for c in n.columns if c not in ('sitrep','version','date','province','section','snippet','week_start','iso_week')]
nr=n.groupby(['sitrep','version','date','week_start','iso_week','province'],as_index=False)[metrics].first()   # one value per province-report
def agg(df,spec,name):
    g=df.groupby(['province','week_start','iso_week'])
    out=g.agg(**spec).reset_index()
    cnt=df.groupby(['province','week_start']).sitrep.nunique().rename('n_reports_with_data').reset_index()
    out=out.merge(cnt,on=['province','week_start'])
    return out
lab=agg(nr[nr[['lab_samples','lab_positivity_pct','lab_positives']].notna().any(axis=1)],dict(lab_samples_sum=('lab_samples','sum'),lab_samples_mean_per_report=('lab_samples','mean'),lab_positives_sum=('lab_positives','sum'),lab_positivity_pct_mean=('lab_positivity_pct','mean')),'lab')
save(lab,'province_week_laboratory_testing')
eds=agg(nr[nr[['eds_done','eds_alerts','eds_bodies_swabbed']].notna().any(axis=1)],dict(eds_alerts_sum=('eds_alerts','sum'),eds_done_sum=('eds_done','sum'),eds_bodies_swabbed_sum=('eds_bodies_swabbed','sum'),reports_mentioning_resistance=('eds_community_resistance','sum')),'eds')
eds['prop_eds_done']=np.where(eds.eds_alerts_sum>0,eds.eds_done_sum/eds.eds_alerts_sum,np.nan)
eds.loc[eds.prop_eds_done>1,'prop_eds_done']=np.nan
save(eds,'province_week_safe_burials_EDS')
pci=agg(nr[nr[['rings_opened','households_decontaminated']].notna().any(axis=1)],dict(rings_opened_sum=('rings_opened','sum'),rings_identified_sum=('rings_identified','sum'),households_decontaminated_sum=('households_decontaminated','sum'),households_identified_sum=('households_identified','sum')),'pci')
pci['prop_rings_opened']=np.where(pci.rings_identified_sum>0,pci.rings_opened_sum/pci.rings_identified_sum,np.nan)
pci['prop_households_decontaminated']=np.where(pci.households_identified_sum>0,pci.households_decontaminated_sum/pci.households_identified_sum,np.nan)
save(pci,'province_week_ring_and_decontamination')
care=agg(nr[nr[['bed_occupancy_pct','patients_hospitalised','admissions']].notna().any(axis=1)],dict(bed_occupancy_pct_mean=('bed_occupancy_pct','mean'),patients_hospitalised_mean=('patients_hospitalised','mean'),beds_capacity_mean=('beds_capacity','mean'),admissions_sum=('admissions','sum')),'care')
save(care,'province_week_bed_occupancy')
vac=agg(nr[nr.vaccinated_cumulative.notna()],dict(vaccinated_cumulative_max=('vaccinated_cumulative','max'),doses_received_max=('doses_received','max')),'vac')
save(vac,'province_week_vaccination')
crec=agg(nr[nr[['home_visits','people_reached','community_resistance_mention']].notna().any(axis=1)],dict(home_visits_sum=('home_visits','sum'),people_reached_sum=('people_reached','sum'),reports_mentioning_resistance_or_rumours=('community_resistance_mention','sum')),'crec')
save(crec,'province_week_community_engagement')
# province-level community vs CTE deaths (from the zone table's province rows)
pv=rd('out/t2_prov_clean.csv'); pv['date']=pv['sitrep'].map(idx.assign(sitrep=idx.sitrep.astype(int)).drop_duplicates('sitrep').set_index('sitrep').date)
pv=wk(pv.dropna(subset=['date']))
pv=pv[pv.deaths_comm.notna()|pv.deaths_cte.notna()]
pv['province']=pv.province.fillna('NATIONAL')
pw=pv.groupby(['province','week_start','iso_week']).agg(n_reports=('sitrep','nunique'),new_cases_swab=('new_cases','sum'),deaths_community=('deaths_comm','sum'),deaths_cte=('deaths_cte','sum')).reset_index()
pw['prop_deaths_community']=np.where((pw.deaths_community+pw.deaths_cte)>0,pw.deaths_community/(pw.deaths_community+pw.deaths_cte),np.nan)
save(pw,'province_week_community_death_share')
