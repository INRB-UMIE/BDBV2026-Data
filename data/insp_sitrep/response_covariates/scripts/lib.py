import re,csv,glob,os,unicodedata
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def strip_acc(s): return ''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn')
def key(s): return re.sub(r'[^a-z0-9]+',' ',strip_acc(s).lower()).strip()
PROVS={'ituri':'Ituri','nord kivu':'Nord-Kivu','sud kivu':'Sud-Kivu','haut uele':'Haut-Uele','bas uele':'Bas-Uele','tshopo':'Tshopo','sud ubangi':'Sud-Ubangi','nord ubangi':'Nord-Ubangi','maniema':'Maniema','kinshasa':'Kinshasa','tanganyika':'Tanganyika','haut katanga':'Haut-Katanga','equateur':'Equateur','kasai':'Kasai','lualaba':'Lualaba'}
def prov(s):
    return PROVS.get(key(s))
# canonical HZ names (sitrep spelling normalised)
HZALIAS={'gety':'Gethy','gethy':'Gethy','nia nia':'Nia-Nia','niania':'Nia-Nia','miti murhesa':'Miti-Murhesa','makiso kisangani':'Makiso-Kisangani','makiso':'Makiso-Kisangani','wanie rukula':'Wanierukula','wanierukula':'Wanierukula','boma mangbetu':'Boma-Mangbetu','boma':'Boma-Mangbetu','mangbetu':'Boma-Mangbetu','bunia':'Bunia','tchomia':'Tchomia','aungba':'Aungba','kibirizi':'Kibirizi','nyankunde':'Nyankunde','rwampara':'Rwampara','mongbwalu':'Mongbwalu','kyondo':'Kyondo','kalunguta':'Kalunguta','mutwanga':'Mutwanga','manguredjipa':'Manguredjipa','makiso':'Makiso-Kisangani','kisangani':'Makiso-Kisangani','lubunga':'Lubunga','bambu':'Bambu','bambu mines':'Bambu','bambu mine':'Bambu','mabalako':'Mabalako','alimbongo':'Alimbongo','nizi':'Nizi','niizi':'Nizi'}
def hz(name):
    k=key(name)
    return HZALIAS.get(k, ' '.join(w.capitalize() if w not in ('de','du','la') else w for w in k.split()) if False else name.strip().replace('’',"'"))
def load_index():
    rows=list(csv.DictReader(open(os.path.join(ROOT,'out','report_index.csv'))))
    return rows
NUM=re.compile(r'^-?\d[\d\s ]*([.,]\d+)?\s*%?$')
def tonum(s):
    s=s.replace(' ',' ').strip()
    pct = s.endswith('%')
    s=s.replace('%','').replace(' ','').replace(',','.')
    try: return float(s)
    except: return None
def cells(line):
    """split a layout line into (text,start,end) cells separated by 2+ spaces"""
    out=[];
    for m in re.finditer(r'\S(?:.*?\S)?(?=\s{2,}|\s*$)',line):
        out.append((m.group(0),m.start(),m.end()))
    return out

MONTHS={'janvier':1,'fevrier':2,'mars':3,'avril':4,'mai':5,'juin':6,'juillet':7,'aout':8,'septembre':9,'octobre':10,'novembre':11,'decembre':12}
def table_date(text):
    """date stated in the province/zone case table caption (data reference date)"""
    for m in re.finditer(r'(?:\bau|situation du|en date du|cumul au)\s+(\d{1,2})(?:er)?\s+([A-Za-zéûèÉ]+)\s+(\d{4})',text[:20000],re.I):
        mo=MONTHS.get(strip_acc(m.group(2).lower()))
        if mo: return '%s-%02d-%02d'%(m.group(3),mo,int(m.group(1)))
    return ''
