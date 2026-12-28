import pathlib,json,re,gzip,sys,unicodedata,os
from urllib.parse import urlparse,unquote
from lxml.html import fromstring
pub=pathlib.Path('../../japan/public')
def records():
 for p in sorted(pub.glob('*.meta')):
  try:m=json.loads(p.read_text())
  except:continue
  yield p,m
def get(k):
 l=list(pub.glob(k+'*.html.gz'))
 if not l:
  l=list(pathlib.Path('.').glob(k+'*.html.gz'))
 if len(l)!=1:print(k,'Unresolved',len(l));return None
 b=gzip.decompress(l[0].read_bytes())
 try: html=b.decode('utf-8')
 except:
  enc='euc_jp' if 'euc-jp' in str(b[:2000]).lower() else 'cp932'
  html=b.decode(enc,errors='replace')
 return fromstring(re.sub(r'<[?]xml[^>]*[?]>', '', html))
def lines(k):
 s=get(k)
 if s is None:return ''
 for a in s.xpath('//script|//style|//noscript'):a.drop_tree()
 return '\n'.join(re.sub(r'\s+',' ',l) for l in (q.strip() for q in s.itertext()) if l)
def txt(k,pat=None,n=2500,gap=100):
 raw=lines(k)
 if not pat:return raw[:n]
 clips=[];pos=0
 for m in re.finditer(pat,raw,re.I):
  start=max(pos,m.start()-gap)
  end=m.end()+gap
  if end<=pos:continue
  clips.append(raw[start:end])
  pos=end
 return ' … '.join(clips).replace('\n',' ')[:n]
if __name__=='__main__':
 q=sys.argv[1]
 if re.match('^[a-f0-9]{5,}$',q.split()[0]):
  for key in q.split():
   if len(sys.argv)>2 and sys.argv[2]=='url':
    for x,m in records():
     if x.stem.startswith(key):print(key,m['url'])
   else:print(key,txt(key,*sys.argv[2:3],n=int(sys.argv[3]) if len(sys.argv)>3 else 2000,gap=int(sys.argv[4]) if len(sys.argv)>4 else 90))
 else:
  for p,m in records():
   t=unquote(m['url'])+' '+m.get('title','')
   if re.search(q,t,re.I): print(p.stem[:6],m.get('status'),t[:176])
