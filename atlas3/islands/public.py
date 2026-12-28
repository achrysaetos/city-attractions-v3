"""Cache only public tourism, business and visitor listing pages for research."""
from urllib.request import urlopen,Request
from urllib.parse import quote,urljoin,urlsplit,unquote
from urllib.error import HTTPError,URLError
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import gzip,hashlib,json,os,pathlib,re,sys,time,threading
from lxml import html,etree
root=pathlib.Path(__file__).resolve().parent
cache=root/'cache'
cache.mkdir(exist_ok=True)
def normalize(url):
 return quote(url.strip(),safe=':/;?%=&#[]!()+-.@,~*_$')
def paths(url):
 url=normalize(url.split('#')[0]);domain=urlsplit(url).netloc
 assert url.startswith(('https://','http://')) and re.fullmatch(r'[A-Za-z0-9\.\-]+',domain) and (not re.match(r'\d',domain) or domain in ('1918bar.sg','1-altitudecoast.sg','3mealsaday.sg','49seats.com'))
 n=hashlib.sha256(url.encode()).hexdigest()[:20];base=cache/domain
 base.mkdir(exist_ok=True)
 return url,base/(n+'.json'),base/(n+'.gz')
lock=threading.Lock()
last_hit={}
def fetch(url,live=False):
 url,meta,path=paths(url)
 if meta.exists():
  m=json.loads(meta.read_text());return m,gzip.decompress(path.read_bytes()) if path.exists() else b''
 if not live:return {},b''
 h=urlsplit(url).netloc
 with lock:
  left=max(time.monotonic(),max(last_hit.values(),default=0)+7.25)
  delay=max(0,left-time.monotonic());last_hit[h]=left
 if delay:time.sleep(delay)
 m=dict(url=url,date=datetime.now(timezone.utc).strftime('%Y-%m-%d'))
 raw=b''
 try:
  with urlopen(Request(url,headers={'Accept':'text/html, application/xml, application/json,*/*;q=0.5','User-Agent':'AtlasVisitorGuideResearch/1.0'}),timeout=22) as response:
   m['code']=response.status;m['final']=response.url;m['content_type']=str(response.headers.get('Content-Type'));raw=response.read(9_000_000)
   if response.headers.get('Content-Encoding')=='gzip':raw=gzip.decompress(raw)
   m['length']=len(raw)
   if urlsplit(url).path.lower().endswith('.pdf') and raw.startswith(b'%PDF'):
    import subprocess,html as html_std
    pdftext=subprocess.run(['pdftotext','-layout','-','-'],input=raw,capture_output=True,timeout=18)
    m['text_extracted']=True
    raw=('<html><body>'+html_std.escape(pdftext.stdout.decode('utf8','replace'))+'</body></html>').encode('utf8')
   elif not any(x in m['content_type'].lower() for x in ('html','text','json','xml','gzip','x-www-form-urlencoded','javascript')): raw=b''
 except Exception as e:
  m['error']=str(e)[:300];m['code']=getattr(e,'code',0)
 if raw:
  path.write_bytes(gzip.compress(raw,compresslevel=4))
 if m.get('code') or '403' in m.get('error',''):meta.write_text(json.dumps(m,ensure_ascii=False))
 return m,raw
def tree(raw):
 try:return html.fromstring(raw.decode('utf-8','replace').replace('<?xml','<!--?xml').replace('?>','?-->') if raw.startswith(b'<?xml') else raw.decode('utf-8','replace'))
 except Exception:return html.fromstring(b'<html/>')
def clean(s):return ' '.join((s or '').split())
def textbody(d):
 for e in d.xpath('//script|//style|//footer|//head|//nav|//svg|//noscript'):e.drop_tree()
 return clean(' '.join(d.itertext()))
def links(url):
 m,raw=fetch(url);d=tree(raw);u=m.get('final',url)
 return list(dict.fromkeys((clean(' '.join(a.itertext())),urljoin(u,a.get('href'))) for a in d.xpath('//a[@href]')))
def inspect(url,mode='summary',live=False):
 m,raw=fetch(url,live);d=tree(raw)
 content=[str(m.get('code','-')),url,str(len(raw)),clean(' '.join(d.xpath('//title/text()')))[:160]]
 if m.get('final',url)!=url:content+=['→',m['final']]
 if m.get('error'):content+=[m['error']]
 s=[' '.join(content)]
 if mode.startswith('links'):
  s.extend(t+'\t'+link for t,link in links(url) if ':' not in mode or re.search(mode.split(':',1)[1],t+' '+link,flags=re.I))
 if mode.startswith('body'):s.append(textbody(d)[:int(mode[4:] or 4500)])
 if mode.startswith('raw'):s.append(raw.decode('utf8','replace')[:int(mode[3:] or 4500)])
 return '\n'.join(s)
def browse(urls,mode='summary',live=True):
 errors=0
 for u in dict.fromkeys(urls):
  ans=inspect(u,mode,live);print(ans,flush=True)
  errors=errors+1 if ans.startswith('503 ') else 0
  if errors>=2:
   print('Pause on public availability errors.',flush=True)
   break
if __name__=='__main__':
 mode=sys.argv[1] if len(sys.argv)>1 else 'summary'
 urls=sys.argv[2:] if len(sys.argv)>2 else [line.strip() for line in sys.stdin if line.startswith('http')]
 browse(urls,mode,True)
