import sys,re
sys.path.insert(0,'scripts')
import pandas as pd
from lib import *
from narr import PROVRX
hzn=pd.read_csv('out/t2_hz_clean.csv',keep_default_na=False,na_values=[''])
names=sorted(set(hzn.health_zone.dropna())-{'UNALLOCATED','Tshopo','nan','ITURI'},key=len,reverse=True)
alias={'Gety':'Gethy','Niania':'Nia-Nia','Nia Nia':'Nia-Nia','Nia-nia':'Nia-Nia','Bambu-mine':'Bambu','Bambu mines':'Bambu','Bambu-Mines':'Bambu','Makiso':'Makiso-Kisangani','Kisangani':'Makiso-Kisangani','Miti Murhesa':'Miti-Murhesa','Wanierukula':'Wanie-Rukula','Boma':'Boma Mangbetu','Mangbetu':'Boma Mangbetu','Mambasa':'Mambasa','Kigonze':'Kigonze'}
allnames=names+[a for a in alias if a not in names]
HZRX=re.compile(r'(?<![A-Za-zÀ-ÿ])('+'|'.join(re.escape(n) for n in allnames)+r')(?![A-Za-zÀ-ÿ])')
EV={
 'community_resistance':r'r[ée]sistances?\s+communautaires?|r[ée]sistances?|refus\s+(?:des?\s+)?(?:familles?|du\s+(?:d[ée]pistage|screening|suivi)|de\s+(?:l.EDS|swab|se)|communautaire)|r[ée]ticences?|hostilit[ée]|rejet\s+de\s+la\s+riposte|agress[ée]s?\s+(?:les\s+)?(?:[ée]quipes|agents)',
 'insecurity':r'ins[ée]curit[ée]|situation\s+s[ée]curitaire|hommes?\s+arm[ée]s?|groupes?\s+arm[ée]s?|attaques?|incursions?|\bADF\b|CODECO|milices?|sabotage|embuscade|pillage|enl[èe]vement|tirs?\b|affrontements?|exactions',
 'strike_unpaid':r'gr[èe]ves?|non[\s-]paiement|impay[ée]s?|arri[ée]r[ée]s?\s+de\s+(?:paie|prime|salaire)|sit-?in|paiement\s+des\s+(?:primes|prestataires|agents|[ée]quipes)|paralysie',
 'access_constraint':r'inaccessibles?|enclav[ée]e?s?|acc[èe]s\s+(?:limit[ée]|difficile|restreint|impossible)|difficult[ée]s?\s+d.acc[èe]s|route\s+(?:coup[ée]e|impraticable)|barri[èe]re\s+(?:de\s+pluie|routi)',
 'lab_opening':r'(?:installation|ouverture|mise\s+en\s+place|op[ée]rationnalisation|extension)[^.;]{0,60}laboratoires?|laboratoires?\s+(?:de\s+proximit[ée]|mobile|d[ée]centralis[ée])|nouveau\s+laboratoire',
 'treatment_centre_opening':r'(?:ouverture|construction|installation|inauguration|mise\s+en\s+service|op[ée]rationnalisation|extension)[^.;]{0,60}(?:CTE|CT\b|CTC|centre\s+de\s+traitement|centre\s+de\s+transit|unit[ée]\s+d.isolement|site\s+de\s+prise\s+en\s+charge)|(?:CTE|CT\b|centre\s+de\s+transit)[^.;]{0,40}(?:ouvert|construit|install[ée]|op[ée]rationnel)',
 'vaccination_start':r'(?:vaccination|vaccin)[^.;]{0,60}(?:d[ée]marr|lanc|d[ée]but|d[ée]marr[ée]e|commenc|d[ée]ploy|premi[èe]res?\s+doses)|(?:lancement|d[ée]marrage|d[ée]but|d[ée]ploiement)[^.;]{0,40}(?:vaccination|vaccin)',
 'contact_followup_gap':r'n.ont\s+pas\s+(?:transmis|rapport[ée])[^.;]{0,50}(?:suivi|contacts?)|(?:suivi\s+des\s+contacts?|contacts?)[^.;]{0,60}(?:faible|insuffisant|non\s+(?:suivis|vus)|perdus\s+de\s+vue)|perdus?\s+de\s+vue'
}
EVC={k:re.compile(v,re.I) for k,v in EV.items()}
PRX=re.compile(PROVRX)
def sentences(text):
    t=re.sub(r'\s+',' ',text)
    t=re.sub(r'(\d+\.\d+(?:\.\d+)*\.?)\s+',' ',t) if False else t
    parts=re.split(r'(?<=[.;!?])\s+(?=[A-ZÉ•●▪])|\s[•●▪]\s',t)
    return [p.strip() for p in parts if 25<len(p)<700]
BEFORE={'contact_followup_gap_report'}
EVC['contact_followup_gap_report']=re.compile(r"n.ont\s+pas\s+(?:transmis|rapport[ée])[^.;]{0,50}(?:suivi|contacts?)",re.I)
EVC['contact_followup_gap']=re.compile(r"(?:faible\s+suivi\s+des\s+contacts?|contacts?\s+non\s+vus|suivi\s+des\s+contacts?\s+(?:insuffisant|faible|sous-optimal)|perdus?\s+de\s+vue)[^.;]{0,15}",re.I)
def clause_after(sn,end,maxlen=110):
    seg=sn[end:end+maxlen]
    cut=re.search(r'[.;:](?!\d)|\s[•●▪]\s|\s(?:Au|En|À la)\s+(?:Nord|Sud|Haut|Bas|Ituri|Tshopo)',seg)
    return seg[:cut.start()] if cut else seg
def run():
    dates=pd.read_csv('out/report_dates_final.csv',dtype={'version':str},keep_default_na=False)
    rows=[]
    for _,r in dates.iterrows():
        t=open(os.path.join(ROOT,'text',r.file),encoding='utf8',errors='ignore').read()
        if len(t)<2000: continue
        for sn in sentences(t):
            for k,rx in EVC.items():
                for m in rx.finditer(sn):
                    if k in BEFORE: win=sn[max(0,m.start()-110):m.start()]
                    else: win=clause_after(sn,m.end())
                    hz=sorted(set(alias.get(x,x) for x in HZRX.findall(win)))
                    if hz:
                        for h in hz: rows.append(dict(sitrep=r.sitrep,version=r.version,date=r.date,event=k,health_zone=h,province=None,matched=m.group(0)[:60],sentence=sn[:400]))
                    else:
                        # province-level mention only when the province is named in the clause
                        pv=sorted(set(prov(x) for x in PRX.findall(win) if prov(x)))
                        for p in pv: rows.append(dict(sitrep=r.sitrep,version=r.version,date=r.date,event=k,health_zone=None,province=p,matched=m.group(0)[:60],sentence=sn[:400]))
                    break
    d=pd.DataFrame(rows).drop_duplicates(['sitrep','version','event','health_zone','province'])
    return d
if __name__=='__main__':
    d=run(); d.to_csv('out/events_raw.csv',index=False)
    print(d.shape); print(d.groupby('event').agg(n=('sitrep','size'),reports=('sitrep','nunique'),hz=('health_zone',lambda x:x.notna().sum())))
