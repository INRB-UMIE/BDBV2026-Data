import sys,re,statistics
sys.path.insert(0,'scripts')
from lib import *
COLS=['cases_cum','deaths_cum','cfr','new_cases','deaths_comm','deaths_cte','deaths_total']
HEAD=re.compile(r'Province\s*/\s*(?:ZS|Zone\s+de(?:\s+sant|\s*$))|Nombre\s+cumulatif|Cas\s*\(n\)|Cas\s+confirm.s\s+D.c.s\s+confirm.s',re.I)
CONT={'mangbetu','kisangani','rukula','murhesa','kivu'}
def split_tokens(rest):
    rest=re.sub(r'(\d)\s+%',r'\1%',rest)
    toks=[]
    for m in re.finditer(r'\S+(?: \S+)*',rest):
        parts=m.group(0).split(' ');pos=m.start();idx=0;cur='';cs=None;merged=[]
        for p in parts:
            if cur and re.fullmatch(r'\d{3}',p) and re.fullmatch(r'\d{1,3}(?: \d{3})*',cur): cur+=' '+p
            else:
                if cur: merged.append((cur,cs))
                cur=p;cs=pos+idx
            idx+=len(p)+1
        if cur: merged.append((cur,cs))
        for c,s in merged: toks.append((c,s,s+len(c)))
    return toks
def raw_rows(text):
    pages=text.split('\f')
    started=False;rows=[];done=False
    for pi,pg in enumerate(pages):
        pending=None
        for l in pg.split('\n'):
            if done: break
            if not started:
                if HEAD.search(l): started=True
                continue
            if not l.strip(): continue
            s=l.rstrip()
            s=re.sub(r'(?<=\s)(?:[–—]|ND|NA|n\.a\.)(?=\s|$)',lambda m_:' '*len(m_.group(0)),s)
            m=re.match(r'^(\s*)([^\d\s][^\d]*?)\s+(\d[\d\s,.%]*)$',s)
            if m: name=m.group(2).strip();rest=m.group(3);off=m.start(3)
            else:
                m2=re.match(r'^(\s*)(\d[\d\s,.%]*)$',s)
                if m2 and pending: name=pending;rest=m2.group(2);off=m2.start(2);pending=None
                else:
                    t=s.strip()
                    if re.fullmatch(r'[A-Za-zÀ-ÿ\'’\-\. /]{2,30}',t):
                        if t.lower() in CONT and rows: 
                            rows[-1]['name']=(rows[-1]['name']+('' if rows[-1]['name'].endswith('-') else ' ')+t)
                        elif prov(t) is not None and rows is not None: rows.append({'name':t,'toks':[],'page':pi,'marker':True}); pending=None
                        else: pending=t
                    continue
            toks=[(c,a+off,b+off) for c,a,b in split_tokens(rest)]
            toks=[x for x in toks if NUM.match(x[0])]
            if len(toks)<2: continue
            rows.append({'name':name,'toks':toks,'page':pi})
            if re.match(r'^total',name,re.I): done=True
    return rows
def parse_t2(text):
    rows=raw_rows(text)
    if not rows: return None
    full=[r for r in rows if len(r['toks'])==7]
    if not full:
        short=[r for r in rows if len(r['toks'])==3]
        if len(short)<3: return None
        out=[];curprov=None
        for r in rows:
            nm=re.sub(r'[\*\u2020]+$','',r['name'].strip()).strip(); p=prov(nm); toks=r['toks']
            if nm.lower().startswith('sous'): continue
            if nm.lower().startswith('total'): out.append(dict(province=None,name='Total',is_prov=True,is_total=True,cases_cum=tonum(toks[0][0]) if toks else None,deaths_cum=tonum(toks[1][0]) if len(toks)>1 else None));continue
            if r.get('marker'): curprov=p; continue
            if len(toks)<2: continue
            vals={'cases_cum':tonum(toks[0][0]),'deaths_cum':tonum(toks[1][0])}
            if len(toks)>2: vals['cfr']=tonum(toks[2][0])
            isprov=p is not None and (p!=curprov or nm.isupper())
            if isprov: curprov=p
            out.append(dict(province=curprov,name=nm,is_prov=isprov,is_total=False,**vals))
        return out
    cent=[statistics.median([(r['toks'][j][1]+r['toks'][j][2])/2 for r in full]) for j in range(7)]
    rel=[c-cent[2] for c in cent]
    pagecfr={}
    for p in set(r['page'] for r in rows):
        xs=[(t[1]+t[2])/2 for r in rows if r['page']==p for t in r['toks'] if t[0].endswith('%')]
        if xs: pagecfr[p]=statistics.median(xs)
    out=[];curprov=None
    for r in rows:
        vals={}
        toks=r['toks']
        if r.get('marker') or r['name'].lower().startswith('sous'):
            if r.get('marker'): curprov=prov(r['name'])
            continue
        if len(toks)==7:
            for j,(c,a,b) in enumerate(toks): vals[COLS[j]]=tonum(c)
        else:
            pf=[q for q in full if q['page']==r['page']]
            if pf: exp=[statistics.median([(q['toks'][j][1]+q['toks'][j][2])/2 for q in pf]) for j in range(7)]
            else:
                base=pagecfr.get(r['page'],cent[2]); exp=[base+d for d in rel]
            k=next((i for i,t in enumerate(toks) if t[0].endswith('%')),None)
            if k==2:
                vals['cases_cum']=tonum(toks[0][0]); vals['deaths_cum']=tonum(toks[1][0]); vals['cfr']=tonum(toks[2][0])
                post=toks[3:]
            else:
                post=toks
                if k is not None: post=[t for i,t in enumerate(toks) if i>k]
                if k is not None:
                    vals['cfr']=tonum(toks[k][0])
                    for j,t in enumerate(toks[:k][-2:]): vals[COLS[j]]=tonum(t[0])
            cand=[3,4,5,6] if k is not None else [0,1,3,4,5,6]
            for c,a,b in post:
                x=(a+b)/2
                j=min(cand,key=lambda q:abs(exp[q]-x))
                if COLS[j] not in vals: vals[COLS[j]]=tonum(c)
        nm=r['name'].strip(); nm=re.sub(r'[\*†]+$','',nm).strip()
        p=prov(nm)
        isprov = p is not None and (curprov is None or p!=curprov or nm.lower().startswith(('nord','sud','haut','bas')) and False)
        if p is not None and p==curprov and 'cases_cum' in vals and out and not out[-1]['is_prov']:
            isprov=False   # HZ with same name as province (e.g. Tshopo)
        if nm.lower().startswith('total'): out.append(dict(province=None,name='Total',is_prov=True,is_total=True,**vals));continue
        if isprov: curprov=p
        out.append(dict(province=curprov,name=nm,is_prov=isprov,is_total=False,**vals))
    return out
if __name__=='__main__':
    t=open(sys.argv[1],encoding='utf8',errors='ignore').read()
    out=parse_t2(t)
    if out is None: print('no table');sys.exit()
    for r in out: print(r['province'],'|',r['name'],'|',r['is_prov'],{k:v for k,v in r.items() if k in COLS})
