import urllib.request,urllib.error,urllib.parse,html.parser,pathlib,time,re,sys,hashlib,json
from pathlib import Path
here=Path(__file__).absolute().parent
root=here.parent.parent
allowed={'lostplate.com','untourfoodtours.com','nowshenzhen.com','www.beijinghikers.com','www.shanghaimarathon.com','goshopshanghai.com','www.smtdc.com','www.shanghaiairport.com','www.shmetro.com','www.eyeshenzhen.com','www.amazingshenzhen.com.cn','www.shanghaimuseum.net','www.shanghaidisneyresort.com','chaoyangtheatre.com','www.cookinshanghai.com','www.hutongcuisine.com','www.thebeijinger.com','www.smartshanghai.com','www.fairmont.com','www.marriott.com','www.szxpark.com','www.sz.gov.cn','www.shanghai.gov.cn','english.shanghai.gov.cn','english.beijing.gov.cn','www.beijing.gov.cn','www.visitbeijing.com.cn','english.visitbeijing.com.cn','www.greatleapbrewing.com','www.amazingshenzhen.com.cn','www.shanghaimaxicheng.com','www.mutianyugreatwall.com','www.dpm.org.cn','intl.dpm.org.cn','www.nlc.cn','www.swireproperties.com','www.canalmuseum.org.cn','www.capitalmuseum.org.cn','www.fourseasons.com','www.mmbund.com','www.hutongcuisine.com','www.shangri-la.com','www.travelchinaguide.com','www.chinadiscovery.com','www.chinahighlights.com','www.beijing-visitor.com'}
class Visible(html.parser.HTMLParser):
 def __init__(self): super().__init__();self.hidden=[];self.links=[];self.out=[];self.link=None
 def handle_starttag(self,t,a):
  if t in ('script','style','noscript','svg'):self.hidden.append(t)
  if not self.hidden and t=='a':
   url=dict(a).get('href')
   if url:self.link=[url,'']
 def handle_endtag(self,t):
  if self.hidden and self.hidden[-1]==t:self.hidden.pop()
  if not self.hidden and t=='a' and self.link:
   self.links.append(self.link)
   self.link=None
 def handle_data(self,d):
  if self.hidden:return
  d=' '.join(d.split())
  if d:
   self.out.append(d)
   if self.link:self.link[1]+=d
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args):return None
def pathkey(url):return hashlib.sha256(url.encode()).hexdigest()[:16]
def norm(url):
 tag=url.split('-')
 if tag[0] in ('sh','sz','bj') and tag[-1].isdigit():
  c=tag[0]
  return (root/'blind'/c/'team'/f'{c}.discovery.tsv').read_text().splitlines()[int(tag[-1])].split('\t')[2]
 return url
def cached(url):
 path=here/'references'/f'{pathkey(url)}.tsv'
 if not path.exists():return None
 ls=path.read_text().splitlines()
 return [line.split('\t')for line in ls]
def fetch(url):
 url=norm(url)
 host=urllib.parse.urlsplit(url).netloc
 assert host in allowed and url.startswith('https://') and not re.search(r'\s',url),url
 s=cached(url)
 if s is not None:return s
 (here/'references').mkdir(exist_ok=True)
 path=here/'references'/f'{pathkey(url)}.tsv'
 log=here/'references'/'requests.tsv'
 if log.exists():
  for line in reversed(log.read_text().splitlines()):
   tm,h,who,status=line.split('\t')
   if h!=host:continue
   if status in ('403','401','451','429','DENIED'): raise RuntimeError('Domain denied. Stopped.')
   wait=8+float(tm)-time.time()
   if wait>0:time.sleep(wait)
   break
 opener=urllib.request.build_opener(NoRedirect)
 req=urllib.request.Request(url,headers={'User-Agent':'AtlasReview/1.0 (public visitor information verification)','Accept':'text/html'})
 status=''
 try:
  with opener.open(req,timeout=25) as r:
   status=str(r.status)
   raw=r.read(3*1024*1024)
   charset=r.headers.get_content_charset()or 'utf-8'
   body=raw.decode(charset,'replace')
   if body.count('�')>12:
    m=re.search(r'charset=["\']?(gb2312|gbk|gb18030)',body[:3600],re.I)
    if m: body=raw.decode('gb18030','replace')
   p=Visible();p.feed(body)
   if re.search(r'access denied|\bforbidden\b|captcha|just a moment|rate limit|please verify you are human',' '.join(p.out[:20]),re.I):status='DENIED';return []
   rows=[['source',url]]+[['text',s]for s in p.out]+[['link',a,b] for a,b in p.links if b]
   path.write_text(''.join('\t'.join(' '.join(z.split())for z in x)+'\n' for x in rows))
   return rows
 except urllib.error.HTTPError as e:status=str(e.code);print('HTTP',status,url);return []
 except Exception as e:status='ERROR';print(str(e));raise
 finally:
  with log.open('a')as o:o.write(f'{time.time()}\t{host}\t{url}\t{status}\n')
if __name__=='__main__':
 for u in sys.argv[1:]:
  a=fetch(u);print(u,(' '.join(row[1] for row in a if row[0]=='text'))[:3000])
