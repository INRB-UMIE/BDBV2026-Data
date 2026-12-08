import sys,re
sys.path.insert(0,'scripts')
from ptab import *
PROV_RX=r'(Ituri|Nord[\s-]Kivu|Sud[\s-]Kivu|Haut[\s-]U[ée]l[ée]|Bas[\s-]U[ée]l[ée]|Tshopo|Nord[\s-]Ubangi|Sud[\s-]Ubangi)'
NUMR=r'(\d[\d\s ]*)'
def contacts_table(text):
    rows=read_rows(text,r'Contacts\s+sous',max_lines=14)
    if not rows: return None
    out=[]
    for r in rows:
        p=pname(r['name'])
        if p is None: continue
        v=[t[0] for t in r['toks']]
        if len(v)>=3: out.append((p,v[0],v[1],v[2]))
        elif len(v)==2: out.append((p,v[0],v[1],None))
        if p=='Total': break
    return out or None
def contacts_text(text):
    text=re.sub(r"\s+"," ",text)
    out={}
    pats=[r'(?:à la|au|en|à l\'|dans le|à)\s+'+PROV_RX+r'[^()]{0,15}\(\s*'+NUMR+r'\s*/\s*'+NUMR+r'\s*\)',
          PROV_RX+r'\s*:?\s*\d{1,3}(?:[,.]\d)?\s*%\s*\(\s*'+NUMR+r'\s*/\s*'+NUMR+r'\s*\)']
    for pt in pats:
        for m in re.finditer(pt,text,re.I):
            p=prov(m.group(1)); a=tonum(m.group(2)); b=tonum(m.group(3))
            if b: out.setdefault(p,(p,b,a,100*a/b))
    m=re.search(r'contacts?[^.]{0,80}?(\d{2,3}(?:[,.]\d)?)\s*%\s*\(\s*'+NUMR+r'\s*vus\s+sur\s+'+NUMR+r'\s*(?:à suivre)?',text,re.I)
    if m: out['Total']=('Total',tonum(m.group(3)),tonum(m.group(2)),tonum(m.group(1)))
    return list(out.values()) or None
def contacts_banner(text):
    t=re.sub(r"\s+"," ",text[:12000])
    m=re.search(r'\(Du Jour\)\s*(.{0,90})',t,re.I)
    if m:
        pcs=re.findall(r'(\d{1,3}(?:[,.]\d+)?)\s*%',m.group(1))
        if len(pcs)>=2: return tonum(pcs[1])
    m=re.search(r'SUIVI DES CONTACTS\s*[—-]\s*NATIONAL\s*(\d{1,3}(?:[,.]\d+)?)\s*%',t,re.I)
    if m: return tonum(m.group(1))
    return None
if __name__=='__main__':
    t=open(sys.argv[1],encoding='utf8',errors='ignore').read()
    print(contacts_table(t)); print(contacts_text(t)); print(contacts_banner(t))
