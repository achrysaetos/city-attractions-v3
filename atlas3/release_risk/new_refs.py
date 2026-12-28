from sample import *
from collections import defaultdict
import gzip
ids={ln.split('\t')[4][1:]for ln in Path('shadow2.tsv').read_text().splitlines()if ln.split('\t')[7]=='?' and ln not in Path('shadow.tsv').read_text()}
# Literal URLs are stronger evidence of an external identity than an automatically reused field.
terms=[('-d'+j+'-').encode() for j in ids]
used=0
with open('new-refs.tsv','w')as f:
 for base in ('japan/public','books/ty','independent/japan','independent/coverage-japan'):
  for p in (root/base).rglob('*.gz'):
   if p.stat().st_size>5e6:continue
   try:text=gzip.open(p,'rb').read()
   except:continue
   used+=1
   for marker in terms:
    pos=text.find(marker)
    if pos>=0:print(str(p.relative_to(root)),marker,text[pos-60:pos+120].decode(errors='ignore'),file=f,sep='\t')
print(used,len(ids))
