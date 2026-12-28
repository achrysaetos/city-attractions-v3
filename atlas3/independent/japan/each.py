from lxml.html import fromstring
from pathlib import Path
import sys,re
for f in sys.argv[1].split():
 pth=Path('evidence/'+f+'.html')
 b=pth.read_bytes()
 try:h=fromstring(b.decode('utf8'))
 except:h=fromstring(b)
 for x in h.xpath('//script|//style|//noscript'):x.drop_tree()
 pairs=list(dict.fromkeys((' '.join(x.text_content().split())[:42], x.attrib['href']) for x in h.xpath('//a[@href]') if re.search(sys.argv[2],x.text_content()+' '+x.attrib['href'],re.I)))
 print(f,len(pairs),' | '.join(k+' '+v for k,v in pairs[:int(sys.argv[3]) if len(sys.argv)>3 else 8]))
