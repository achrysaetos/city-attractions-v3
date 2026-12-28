from lxml.html import fromstring
from pathlib import Path
import re,sys
for fname in sys.argv[1].split():
 b=Path('evidence/'+fname+'.html').read_bytes()
 if not b:print(fname,'empty');continue
 try:s=fromstring(b.decode("utf-8"))
 except:s=fromstring(b)
 for el in s.xpath('//script|//style|//noscript'):el.drop_tree()
 raw='\n'.join(re.sub(r'\s+',' ',x).strip() for x in s.itertext() if x.strip())
 if len(sys.argv)>2:
  pos=0;out=[]
  gap=int(sys.argv[4]) if len(sys.argv)>4 else 41
  for m in re.finditer(sys.argv[2],raw,re.I):
   start=max(pos,m.start()-gap);end=m.end()+gap
   if end<=pos:continue
   out.append(raw[start:end])
   pos=end
  raw=' … '.join(out)
 print(fname,raw[:int(sys.argv[3]) if len(sys.argv)>3 else 1300])
