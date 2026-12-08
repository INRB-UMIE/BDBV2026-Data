import sys,re
sys.path.insert(0,'scripts')
from lib import *
PROVRX=r"(Ituri|Nord[\s\-–]Kivu|Sud[\s\-–]Kivu|Haut[\s\-–]U[ée]l[ée]|Bas[\s\-–]U[ée]l[ée]|Tshopo|Nord[\s\-–]Ubangi|Sud[\s\-–]Ubangi|Kinshasa)"
SECS=[('lab',r'Laboratoire'),('pci',r'Pr[ée]vention et Contr[ôo]le(?: de)? l.Infection|PCI\s*/\s*(?:WASH|EDS)|PCI et EDS'),('eds',r'Enterrements? dignes?'),
      ('care',r'Prise en charge(?: holistique)?|PEC|Prise en charge clinique'),('vacc',r'Vaccination'),('csse',r'Continuit[ée] des (?:soins|services)'),
      ('crec',r'Communication sur les risques|CREC|RCCE|Communication'),('smsps',r'Sant[ée] mentale'),('logi',r'Logistique'),('secu',r'S[ée]curit[ée]'),('psea',r'PSEA'),('coord',r'Coordination'),
      ('surv',r'Surveillance(?: [ée]pid[ée]miologique)?'),('poe',r'Points? (?:de contr[ôo]le|d.entr[ée]es?)')]
HEAD=re.compile(r'^\s*(?:\d+(?:\.\d+)*\.?\s*)?(?:[—\-]\s*)?('+'|'.join(p for _,p in SECS)+r')\b[^\n]{0,70}$',re.I)
def sections(text):
    """return dict sec-> text, splitting on heading lines (short lines that start with a pillar name)"""
    lines=text.split('\n'); marks=[]
    for i,l in enumerate(lines):
        if len(l.strip())>85: continue
        m=HEAD.match(l)
        if not m: continue
        head=m.group(1)
        for name,pat in SECS:
            if re.fullmatch(pat,head,re.I) or re.match(pat,head,re.I):
                # avoid sentences: heading must not end with a period-comma sentence
                if re.search(r'[a-z]\s+(?:de|du|des|la|le|les|au|aux|en)\s',l.strip()[len(head):len(head)+4]): break
                marks.append((i,name)); break
    out={}
    for k,(i,name) in enumerate(marks):
        j=marks[k+1][0] if k+1<len(marks) else len(lines)
        out.setdefault(name,'')
        out[name]+='\n'.join(lines[i:j])+'\n'
    return out
CUT=re.compile(r'\s\d+(?:\.\d+){1,3}\.?\s+[A-ZÉ]|\sD[ée]fis?\b|\sD[ée]fi majeur|\sRecommandations?\b|\sProchaines? [ée]tapes?')
def province_paras(sec):
    """split a section into (province, paragraph): 'Province :' anywhere, or bullet/sentence-initial 'En Province,'"""
    t=re.sub(r'\s+',' ',sec)
    pat=re.compile(r'(?:(?:^|\s)(?:[-–]\s*)?(?:En |Au |À la |A la |Dans le )?'+PROVRX+r'\s*(?:\(\d+[^)]{0,30}\))?\s*:)|(?:(?:^|[•●▪·]\s*|\.\s+|;\s+)(?:En |Au |À la |A la |Dans le |À |Dans la province (?:de |du |d\')?)'+PROVRX+r'\s*,\s)')
    ms=list(pat.finditer(t))
    res=[]
    for k,m in enumerate(ms):
        e=ms[k+1].start() if k+1<len(ms) else len(t)
        par=t[m.end():e].strip()
        c=CUT.search(' '+par)
        if c: par=par[:max(0,c.start()-1)]
        g=[x for x in m.groups() if x]
        res.append((prov(g[0]),par))
    return res
if __name__=='__main__':
    t=open(sys.argv[1],encoding='utf8',errors='ignore').read()
    s=sections(t); print({k:len(v) for k,v in s.items()})
    for sec in sys.argv[2:]:
        print('=====',sec)
        for p,par in province_paras(s.get(sec,'')): print(p,'|',par[:230])
