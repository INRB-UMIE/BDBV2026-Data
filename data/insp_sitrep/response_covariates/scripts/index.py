import re,glob,os,csv
MONTHS={'janvier':1,'fevrier':2,'mars':3,'avril':4,'mai':5,'juin':6,'juillet':7,'aout':8,'septembre':9,'octobre':10,'novembre':11,'decembre':12}
def norm(s):
    s=s.lower()
    for a,b in (('é','e'),('è','e'),('û','u'),('ê','e')): s=s.replace(a,b)
    return s
rx=re.compile(r"Date\s+d[eu]\s+rapport(?:age)?\s*:?\s*(\d{1,2})\s*(?:er)?\s+([A-Za-zéûè]+)\s+(\d{4})",re.I)
rx2=re.compile(r"SitRep[^\n]{0,40}?/(\d{2})/(\d{2})/(\d{4})",re.I)
rx3=re.compile(r"SitRep[^\n]{0,40}?_(\d{2})/(\d{2})/(\d{4})",re.I)
rows=[]
for f in sorted(glob.glob('text/*.txt')):
    t=open(f,encoding='utf8',errors='ignore').read()
    b=os.path.basename(f)
    m=re.search(r'SitRep_MVE_(\d+)[-_](?:2026)(_v\d)?',b)
    n=int(m.group(1)); v=m.group(2) or ''
    rd=''
    d=rx.search(t)
    if d and norm(d.group(2)) in MONTHS: rd='%s-%02d-%02d'%(d.group(3),MONTHS[norm(d.group(2))],int(d.group(1)))
    hd=''
    h=rx2.search(t) or rx3.search(t)
    if h: hd='%s-%s-%s'%(h.group(3),h.group(2),h.group(1))
    rows.append([n,v,rd,hd,len(t),b])
with open('out/report_index.csv','w',newline='') as o:
    w=csv.writer(o); w.writerow(['sitrep','version','report_date','header_date','nchars','file']); w.writerows(rows)
miss=[r for r in rows if not r[2]]
print('no report_date:',[(r[0],r[4]) for r in miss])
print('mismatch:',[(r[0],r[2],r[3]) for r in rows if r[2] and r[3] and r[2]!=r[3]][:40])
