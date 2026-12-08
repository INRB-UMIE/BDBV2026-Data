import sys,re
sys.path.insert(0,'scripts')
import pandas as pd,numpy as np
from lib import *
from narr import *
N=r'(\d{1,3}(?:[  ]\d{3})+|\d+)'
def num(x):
    if not x: return None
    x=x.replace(chr(160),' ').strip()
    if re.fullmatch(r'\d+[,.]\d+',x): return float(x.replace(',','.'))
    return float(x.replace(' ',''))
def first(par,pats,grp=None):
    for pt in pats:
        m=re.search(pt,par,re.I)
        if m:
            g=[x for x in m.groups() if x]
            if g: return num(g[0] if grp is None else m.group(grp))
    return None
def both(par,pat):
    m=re.search(pat,par,re.I)
    return (num(m.group(1)),num(m.group(2))) if m else (None,None)
def f_lab(par):
    d={}
    d['lab_samples']=first(par,[r'sur\s+'+N+r'\s*nouveaux?\s+[ée]chantillons',r'sur\s+'+N+r'\s*[ée]chantillons',N+r'\s*(?:nouveaux?\s+)?[ée]chantillons?\s+(?:re[cç]us|analys|collect|r[ée]ceptionn|test)',r'(?:analyse|r[ée]ception)\s+de\s+'+N+r'\s+[ée]chantillons',N+r'\s*[ée]chantillons?'])
    d['lab_positivity_pct']=first(par,[r'positivit[ée][^0-9%]{0,45}?(\d{1,3}(?:[,.]\d+)?)\s?%'])
    pos=first(par,[N+r'\s+(?:nouveaux?\s+)?r[ée]sultats?\s+positifs?',N+r'\s+positifs?'])
    if pos is None and re.search(r'(aucun|0)\s+(nouveau\s+)?(r[ée]sultat\s+)?positif|tous\s+(sont\s+)?(r[ée]v[ée]l[ée]s\s+)?n[ée]gatifs?|sans aucun nouveau cas',par,re.I): pos=0.0
    d['lab_positives']=pos
    d['lab_expansion_mention']=int(bool(re.search(r'installation|extension|nouveau laboratoire|laboratoire de proximit|laboratoire mobile|d[ée]centralis',par,re.I)))
    return d
def f_eds(par):
    d={}
    d['eds_done']=first(par,[N+r'\s+(?:alertes\s+)?EDS\s+r[ée]alis[ée]e?s?(?!\s+sur)',r'r[ée]alisation\s+de\s+'+N+r'\s+(?:EDS|enterrements)',N+r'\s+EDS\b',r'r[ée]alis[ée]es?\s+sur\s+\d+\s+(?:alertes\s+)?re[cç]ues'])
    m=re.search(N+r'\s+(?:alertes?\s+)?(?:EDS\s+)?r[ée]alis[ée]e?s?\s+sur\s+'+N+r'\s+(?:alertes\s+)?(?:re[cç]ues|EDS)?',par,re.I)
    if m: d['eds_done']=num(m.group(1)); d['eds_alerts']=num(m.group(2))
    else:
        d['eds_alerts']=first(par,[N+r'\s+alertes?\s+(?:de\s+)?d[ée]c[èe]s\s+(?:re[cç]ues|notifi[ée]es)',r'sur\s+'+N+r'\s+alertes',r'gestion\s+de\s+'+N+r'\s+alertes?',N+r'\s+alertes?\s+(?:EDS|de d[ée]c[èe]s)'])
    d['eds_bodies_swabbed']=first(par,[N+r'\s+(?:corps\s+)?(?:sans vie\s+)?swab[ée]s?',N+r'\s+pr[ée]l[èe]vements?\s+de\s+corps',r'(?:swab|pr[ée]l[èe]vement)\s+de\s+'+N+r'\s+corps',N+r'\s+corps\s+(?:ont\s+[ée]t[ée]\s+)?swab'])
    d['eds_community_resistance']=int(bool(re.search(r'r[ée]sistance|refus|r[ée]ticence|non swab',par,re.I)))
    return d
def f_pci(par):
    d={}
    a,b=both(par,N+r'\s+rings?\s+(?:ont\s+[ée]t[ée]\s+)?ouverts?\s+sur\s+(?:les\s+)?'+N)
    if a is None: a,b=both(par,r'rings?\s+ouverts?\s*:?\s*'+N+r'\s*(?:/|sur)\s*'+N)
    d['rings_opened']=a; d['rings_identified']=b
    a,b=both(par,N+r'\s+m[ée]nages?(?:/structures)?\s+(?:identifi[ée]s\s+)?(?:ont\s+[ée]t[ée]\s+)?d[ée]contamin[ée]s?\s+sur\s+(?:les\s+)?'+N)
    d['households_decontaminated']=a; d['households_identified']=b
    return d
def f_care(par):
    d={}
    d['bed_occupancy_pct']=first(par,[r'(?:taux\s+(?:global\s+)?d.occupation|occupation)[^0-9%]{0,60}?(\d{1,3}(?:[,.]\d+)?)\s?%',r'taux\s+global\s+(?:de\s+)?(\d{1,3}(?:[,.]\d+)?)\s?%'])
    d['patients_hospitalised']=first(par,[N+r'\s+patients?\s+(?:sont\s+|ont\s+[ée]t[ée]\s+)?(?:hospitalis[ée]s?|aux lits|en isolement|pris en charge|au lit)',r'hospitalis[ée]s?\s*:?\s*'+N+r'\s+patients'])
    d['beds_capacity']=first(par,[r'pour\s+'+N+r'\s+lits',r'sur\s+'+N+r'\s+lits'])
    d['admissions']=first(par,[N+r'\s+(?:nouvelles?\s+)?admissions'])
    return d
def f_vacc(par):
    d={}
    d['vaccinated_cumulative']=first(par,[r'cumul\s+de\s+'+N+r'\s+personnes?\s+vaccin[ée]es?',N+r'\s+personnes?\s+vaccin[ée]es?',N+r'\s+vaccin[ée]s'])
    d['doses_received']=first(par,[N+r'\s+doses?\s+re[cç]ues?'])
    return d
def f_crec(par):
    d={}
    d['home_visits']=first(par,[N+r'\s+(?:visites?\s+[àa]\s+domicile|VAD)',r'visites?\s+[àa]\s+domicile\s*(?:\(VAD\))?\s*:?\s*'+N])
    d['people_reached']=first(par,[r'touchant\s+'+N+r'\s+personnes',r'sensibilis[ée]s?\s*:?\s*'+N+r'\s+personnes',N+r'\s+personnes\s+(?:sensibilis|touch|inform)'])
    d['community_resistance_mention']=int(bool(re.search(r'r[ée]sistances?|r[ée]ticences?|refus|rumeurs?|infod[ée]mie',par,re.I)))
    return d
F={'lab':f_lab,'eds':f_eds,'pci':f_pci,'care':f_care,'vacc':f_vacc,'crec':f_crec}
def run():
    dates=pd.read_csv('out/report_dates_final.csv',dtype={'version':str},keep_default_na=False)
    rows=[]
    for _,r in dates.iterrows():
        t=open(os.path.join(ROOT,'text',r.file),encoding='utf8',errors='ignore').read()
        S=sections(t)
        for sec,fn in F.items():
            texts=[S.get(sec,'')]
            if sec=='eds': texts.append(S.get('pci',''))      # EDS often nested under PCI
            for txt in texts:
                if not txt: continue
                for p,par in province_paras(txt):
                    if p is None: continue
                    d=fn(par)
                    if any(v not in (None,0) for v in d.values()) or any(v==0 for v in d.values() if v is not None):
                        rows.append(dict(sitrep=r.sitrep,version=r.version,date=r.date,province=p,section=sec,**d,snippet=par[:320]))
    return pd.DataFrame(rows)
if __name__=='__main__':
    d=run(); d.to_csv('out/narr_raw.csv',index=False)
    print(d.shape)
    for c in [c for c in d.columns if c not in ('sitrep','version','date','province','section')]:
        print(f'{c:28s} n={d[c].notna().sum():5d} reports={d[d[c].notna()].sitrep.nunique():4d}')
