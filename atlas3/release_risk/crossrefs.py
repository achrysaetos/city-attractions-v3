"""Search only local guide and venue archives for explicit address corroboration for Tripadvisor identity."""
from sample import *
import gzip
from urllib.parse import unquote
def scan():
 q=[line.split('\t')for line in Path('shadow.tsv').read_text().splitlines()if line.split('\t')[7]=='?']
 ids={s[4][1:]:s for s in q}
 match=re.compile(r'(?:-d|%2Dd|\b(?:[Tt]ripadvisor|[Ll]ocation)[^<>\n]{0,36})('+'|'.join(ids)+r')\b')
 count=0
 with open('crossrefs.tsv','w') as f:
  for base in ('islands/cache','japan/public','books','guides','independent'):
   for p in (root/base).rglob('*.gz'):
    if not p.is_file()or p.stat().st_size>5e6:continue
    try:text=gzip.open(p,'rt',errors='ignore').read()
    except:continue
    if not re.search(r'tripadvisor',text,re.I):continue
    count+=1
    seen=set()
    for m in match.finditer(text):
     k=m.group(1)
     if k in seen:continue
     seen.add(k);x=ids[k];snippet=' '.join(text[m.start()-60:m.end()+110].split())
     print(x[0],x[3],x[4],x[6],p.relative_to(root),snippet,sep='\t',file=f)
 print(count)
if __name__=='__main__':scan()
