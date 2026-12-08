import sys,re
sys.path.insert(0,'scripts')
from lib import *
from t2 import split_tokens
PH='@@'
def clean_line(s):
    s=s.rstrip()
    s=re.sub(r'(?<=\s)(?:[–—]|ND|NA|n\.a\.|s\.o\.|N/A)(?=\s|$)',lambda m:PH+' '*(len(m.group(0))-2) if len(m.group(0))>=2 else PH[:len(m.group(0))],s)
    return s
def toks_of(rest,off=0):
    t=[(c,a+off,b+off) for c,a,b in split_tokens(rest)]
    out=[]
    for c,a,b in t:
        if c.startswith('@'): out.append((None,a,b))
        elif NUM.match(c): out.append((tonum(c),a,b))
        else:
            # token like "96,0 % (58/60)" or "93 % (53/57)" : take leading number
            mm=re.match(r'^(-?\d[\d\s]*(?:[.,]\d+)?)\s*%?',c)
            if mm: out.append((tonum(mm.group(1)),a,b))
    return out
def read_rows(text,start_pat,max_lines=40,stop_pat=None,flags=re.I,which=0):
    """rows following the which-th match of start_pat. Handles province names wrapped over lines."""
    lines=text.split('\n')
    hits=[i for i,l in enumerate(lines) if re.search(start_pat,l,flags)]
    if len(hits)<=which: return None
    i0=hits[which]
    rows=[];pending=None;n=0
    for l in lines[i0+1:i0+1+max_lines]:
        if stop_pat and re.search(stop_pat,l,flags) and rows: break
        s=clean_line(l)
        if not s.strip(): continue
        m=re.match(r'^(\s*)([^\d\s@][^\d@]*?)\s+((?:\d|@@)[\d\s,.%@()/]*)$',s)
        if m:
            nm=m.group(2).strip(); rest=m.group(3); off=m.start(3)
        else:
            m2=re.match(r'^(\s*)((?:\d|@@)[\d\s,.%@()/]*)$',s)
            if m2 and pending: nm=pending;rest=m2.group(2);off=m2.start(2);pending=None
            else:
                t=s.strip()
                if re.fullmatch(r"[A-Za-zÀ-ÿ'’\-\. ]{2,40}",t):
                    if rows and rows[-1].get('wrap') and key(t) in ('ubangi','general','kivu','uele'):
                        rows[-1]['name']+=' '+t; rows[-1]['wrap']=False
                    else: pending=t
                continue
        tk=toks_of(rest,off)
        if not tk: continue
        rows.append({'name':nm,'toks':tk,'wrap':key(nm) in ('nord','sud','total','haut','bas')})
        pending=None
    return rows
def pname(nm):
    k=key(nm.replace('*',''))
    if k.startswith('total'): return 'Total'
    p=prov(nm.replace('*',''))
    return p
