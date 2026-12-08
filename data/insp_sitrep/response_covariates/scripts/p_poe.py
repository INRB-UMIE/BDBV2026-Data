import sys,re
sys.path.insert(0,'scripts')
from ptab import *
PRX=r"(?:Ituri|Nord[\s-]Kivu|Sud[\s-]Kivu|Haut[\s-]U[ée]l[ée]|Bas[\s-]U[ée]l[ée]|Tshopo|Nord[\s-]Ubangi|Sud[\s-]Ubangi|Global|Ensemble|Total)"
THOU=r'\d{1,3}(?:[ \u00a0]\d{3})+|\d+'
PCT=r'\d{1,3}(?:[,.]\d+)?\s?%'
def partitions(groups,n):
    """split digit groups into n numbers (first group 1-3 digits, later groups exactly 3)"""
    if n==1:
        if len(groups[0])<=3 and all(len(g)==3 for g in groups[1:]): yield [int(''.join(groups))]
        return
    for k in range(1,len(groups)-n+2):
        head=groups[:k]
        if len(head[0])<=3 and all(len(g)==3 for g in head[1:]):
            for rest in partitions(groups[k:],n-1): yield [int(''.join(head))]+rest
def split_counts(raw,n,total_last):
    groups=re.findall(r'\d+',raw.replace('\u00a0',' '))
    sols=list(partitions(groups,n))
    if not sols:
        v=[float(x.replace(' ','')) for x in re.findall(r'\d{1,3}(?: \d{3})+|\d+',raw.replace('\u00a0',' '))]
        return v if len(v)==n else None
    if total_last:
        for sl in sols:
            if abs(sum(sl[:-1])-sl[-1])<=max(2,0.02*sl[-1]): return [float(x) for x in sl]
    return [float(x) for x in sols[0]]
def poe_table(text):
    t=re.sub(r'\s+',' ',text)
    t=re.sub(r'Nord-\s+Indicateurs\s+Ituri\s+Kivu','Indicateurs Ituri Nord-Kivu',t)
    best=None
    for m in re.finditer(r'Indicateurs?\s+((?:'+PRX+r'\s+){2,9})',t,re.I):
        seg=t[m.end():m.end()+3500]
        if re.search(r'voyageurs|personnes pass',seg[:900],re.I): best=m;break
    if not best: return None
    provs=[('Total' if key(x) in('global','ensemble','total') else prov(x)) for x in re.findall(PRX,best.group(1),re.I)]
    n=len(provs); seg=t[best.end():best.end()+4000]
    def nums(pat,kind):
        mm=re.search(pat+r'\s+((?:(?:'+(THOU if kind=='n' else PCT)+r')\s*(?:\(\d+/\d+\))?\s*){'+str(n)+r'})',seg,re.I)
        if not mm: return None
        if kind=='n':
            raw=re.sub(r'\(\d+/\d+\)','',mm.group(1))
            vals=split_counts(raw,n,provs[-1]=='Total') or []
        else:
            vals=[tonum(v) for v in re.findall(PCT,mm.group(1))]
        return vals if len(vals)==n else None
    res={}
    res['travellers']=nums(r'(?:personnes pass[ée]es(?: aux PoE/PoC)?|Nombre des voyageurs|voyageurs pass[ée]s)','n')
    res['pct_screened']=nums(r'(?:% des voyageurs screen[ée]s|Proportion des voyageurs(?: screen[ée]s)?)','p')
    res['pct_handwash']=nums(r'% des voyageurs ayant lav[ée](?: les)?','p')
    res['pct_sensitised']=nums(r'% des voyageurs sensibilis[ée]s','p') or nums(r'% des voyageurs','p')
    res['completeness']=nums(r'Compl[ée]tude des rapports(?: journaliers)?','p')
    res['alerts_notified']=nums(r'Nombre d.alertes notifi[ée]es','n')
    out={}
    for p_i,p in enumerate(provs):
        d={k:(v[p_i] if v else None) for k,v in res.items()}
        if any(x is not None for x in d.values()): out[p]=d
    return out or None
def poe_text(text):
    t=re.sub(r'\s+',' ',text); out={}
    for m in re.finditer(r'(Ituri|Nord[\s-]Kivu|Sud[\s-]Kivu|Haut[\s-]U[ée]l[ée]|Bas[\s-]U[ée]l[ée]|Tshopo|Nord[\s-]Ubangi|Sud[\s-]Ubangi)\s*:\s*('+THOU+r')\s+voyageurs\s+pass[ée]s(.{0,260})',t,re.I):
        p=prov(m.group(1)); seg=m.group(3)
        d={'travellers':tonum(m.group(2))}
        s=re.search(r'screening[^%]{0,30}?(\d{1,3}(?:[,.]\d)?)\s?%',seg,re.I) or re.search(r'(\d{1,3}(?:[,.]\d)?)\s?%\s+screen',seg,re.I)
        if s: d['pct_screened']=tonum(s.group(1))
        h=re.search(r'lavage[^%]{0,25}?(\d{1,3}(?:[,.]\d)?)\s?%',seg,re.I)
        if h: d['pct_handwash']=tonum(h.group(1))
        z=re.search(r'sensibilisation[^%]{0,25}?(\d{1,3}(?:[,.]\d)?)\s?%',seg,re.I)
        if z: d['pct_sensitised']=tonum(z.group(1))
        c=re.search(r'compl[ée]tude[^%]{0,30}?(\d{1,3}(?:[,.]\d)?)\s?%',seg,re.I)
        if c: d['completeness']=tonum(c.group(1))
        out[p]=d
    return out or None
if __name__=='__main__':
    t=open(sys.argv[1],encoding='utf8',errors='ignore').read()
    print(poe_table(t)); print(poe_text(t))


LATE_ORDER=['Ituri','Nord-Kivu','Sud-Kivu','Tshopo','Haut-Uele','Bas-Uele','Sud-Ubangi','Nord-Ubangi']
def poe_late(text):
    """reports ~179-201: numbered-row table, column order inferred (Ituri,N-Kivu,S-Kivu,Tshopo,Haut-Uele,Bas-Uele,Sud-Ubangi[,Nord-Ubangi]); flagged inferred"""
    t=re.sub(r'\s+',' ',text)
    m=re.search(r'Tableau 5\. Situation indicateurs cl[ée]s des PoE/PoC.{0,6000}',t,re.I)
    if not m or 'FOCUS' not in m.group(0)[:300] and 'N° Indicateurs' not in m.group(0)[:300]: return None
    seg=m.group(0)
    def grab(label_rx,kind,maxn=8):
        mm=re.search(label_rx+r'(.{0,200})',seg,re.I)
        if not mm: return None
        tail=mm.group(1)
        if kind=='n':
            tail=re.sub(r'^\s*\d{1,2}\s+','',tail)   # row number
            groups=re.findall(r'\d{1,3}(?: \d{3})+|\d+|ND|N/A',tail)
            return groups[:maxn+1]
        vals=re.findall(r'(\d{1,3}(?:[,.]\d+)?)\s?%|\b(ND|N/A)\b',tail)
        return [tonum(a) if a else None for a,b in vals][:maxn]
    pct_scr=grab(r'proportion des(?: \d)? voyageurs(?: \d)?\s*(?:screen[ée]s)?','p') 
    pct_hw=grab(r'% des voyageurs \d? ?ayant lav[ée]s? les(?: mains)?','p')
    pct_sen=grab(r'% des voyageurs \d? ?(?:sensibilis[ée]s)?','p')
    trav_raw=re.search(r'Nombre des \d? ?voyageurs pass[ée]s?|Nombre des \d ',seg)
    out={}
    tr=re.search(r'Nombre des\s+3\s+(.{0,120}?)\s+voyageurs pass',seg)
    trav=None
    if tr:
        raw=tr.group(1)
        raw=re.sub(r'\b(ND|N/A)\b','',raw)
        for n in (8,7,6):
            v=split_counts(raw,n,False)
            if v and len(v)==n: trav=v;break
    ncol=len(trav) if trav else None
    if not ncol: return None
    order=LATE_ORDER[:ncol] if ncol<=8 else None
    for i,p in enumerate(order):
        d={'travellers':trav[i] if trav else None}
        if pct_scr and i<len(pct_scr): d['pct_screened']=pct_scr[i]
        if pct_hw and i<len(pct_hw): d['pct_handwash']=pct_hw[i]
        if pct_sen and i<len(pct_sen): d['pct_sensitised']=pct_sen[i]
        out[p]=d
    return out or None
