import sys,re
sys.path.insert(0,'scripts')
from ptab import *
COLB=['recv_alive','recv_dead','recv_total','valid_alive','valid_dead','invalid_alive','invalid_dead','suspects_investigated','suspects_transferred']
COLB10=['recv_alive','recv_dead','recv_total','valid_alive','valid_dead','invalid_alive','invalid_dead','suspects_investigated','suspects_not_investigated','suspects_transferred']
def alerts_B(text):
    rows=read_rows(text,r'Vivants\s+D[ée]c[ée]d[ée]s',max_lines=22,stop_pat=r'^\s*(Total\s+G|G[ée]n[ée]ral)')
    if not rows: return None
    rows=[r for r in rows if pname(r['name']) is not None]
    if not rows: return None
    from collections import Counter
    n=Counter(len(r['toks']) for r in rows)
    ncol=10 if n.get(10,0)>=n.get(9,0) and n.get(10,0)>0 else 9
    cols=COLB10 if ncol==10 else COLB
    full=[r for r in rows if len(r['toks'])==ncol]
    cent=None
    if len(full)>=1:
        import statistics
        cent=[statistics.median([(r['toks'][j][1]+r['toks'][j][2])/2 for r in full]) for j in range(ncol)]
    out=[]
    for r in rows:
        p=pname(r['name']); tk=r['toks']
        if len(tk)==ncol: out.append((p,dict(zip(cols,[t[0] for t in tk])))); continue
        if cent is None or len(tk)>ncol: continue
        d={}
        for v,a_,b_ in tk:
            x=(a_+b_)/2; j=min(range(ncol),key=lambda q:abs(cent[q]-x)); d.setdefault(cols[j],v)
        out.append((p,d))
    return out or None
def header_provs(line):
    ps=[]
    for m in re.finditer(r"Ituri|Nord[\s-]Kivu|Sud[\s-]Kivu|Haut[\s-]U[ée]l[ée]|Bas[\s-]U[ée]l[ée]|Tshopo|Nord[\s-]Ubangi|Sud[\s-]Ubangi|Ensemble|Total|Global",line,re.I):
        k=m.group(0); ps.append('Total' if key(k) in('ensemble','total','global') else prov(k))
    return ps
def alerts_A(text):
    lines=text.split('\n')
    for i,l in enumerate(lines):
        if re.search(r'(alertes|Indicateur)',' '.join(lines[max(0,i-6):i+1]),re.I) and len(header_provs(l))>=3 and re.search(r'Indicateur|Total|Ensemble',l):
            # require within 10 lines a row 'alertes'
            blk=lines[i+1:i+16]
            if not any(re.search(r'Alertes',b,re.I) and re.search(r'\d',b) for b in blk[:4]): continue
            provs=header_provs(l); res={}
            for b in blk:
                s=clean_line(b)
                m=re.match(r'^\s*([A-Za-zÀ-ÿ\'’\(\)\-\. /,éè]+?)\s{2,}((?:\d|@@)[\d\s,.%@]*)$',s)
                if not m: continue
                lab=key(m.group(1)); tk=[t[0] for t in toks_of(m.group(2),m.start(2))]
                if len(tk)!=len(provs): continue
                res[lab]=dict(zip(provs,tk))
            if res: return res
    return None
def alerts_A_norm(res):
    """map era-A labels to metrics -> list[(prov,dict)]"""
    m={}
    def grab(keys,metric):
        for lab,d in res.items():
            if any(k in lab for k in keys) and metric not in m:
                m[metric]=d; return
    grab(['nouvelles alertes','alertes remontees','alertes recues'],'recv_total')
    grab(['alertes investiguees'],'alerts_investigated')
    grab(['total des cas suspects','total cas suspects','alertes validees'],'validated_suspects')
    grab(['decedees','deces'],'valid_dead')
    provs=set()
    for d in m.values(): provs|=set(d)
    out=[]
    for p in provs: out.append((p,{k:d.get(p) for k,d in m.items()}))
    return out
if __name__=='__main__':
    t=open(sys.argv[1],encoding='utf8',errors='ignore').read()
    print('B',alerts_B(t)); a=alerts_A(t); print('A',a); 
    if a: print(alerts_A_norm(a))
