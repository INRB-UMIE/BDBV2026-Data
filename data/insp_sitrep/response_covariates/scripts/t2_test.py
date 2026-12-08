import sys,re
sys.path.insert(0,'scripts')
from lib import *
f=sys.argv[1]
lines=open(f,encoding='utf8',errors='ignore').read().split('\n')
# find start
st=None
for i,l in enumerate(lines):
    if re.search(r'(tableau|table)\s*2',l,re.I) and re.search(r'zone',l,re.I): st=i;break
print('start',st)
for l in lines[st:st+25]: print(repr(l[:170]))
