"""Locate comparable named public activities, never count a ticket page as ratings."""
from reference import *
prefix='https://www.viator.com'
chosen={'ky':'/Kyoto/d332-ttd','os':'/Osaka/d333-ttd','bj':'/Beijing/d321-ttd','tw':'/Taipei/d5262-ttd','sh':'/Shanghai/d325-ttd','ty':'/Tokyo/d334-ttd','sg':'/Singapore/d18-ttd','hk':'/Hong-Kong-SAR/d35959-ttd','sz':'/Shenzhen/d27516-ttd'}
def parse(t):
 out={'offers':{},'pages':{},'urls':[]}
 def take(z,key):
  if key not in out[z]:out[z][key]=len(out['urls']);out['urls'].append(key)
 for n,p in links(t,'/tours/|/d[0-9]+'):
  url=urljoin(prefix,p)
  if not url.startswith(prefix):continue
  if re.search(r'/tours/[^/]+/([^/]+)/d[0-9]+-[A-Za-z0-9]+$',url):take('offers',url)
  elif re.search(r'/[^/]+-tours/.+|/[^/]+/d[0-9]+-ttd(?:/|$)',url):take('pages',url)
 out['title']=clean(' '.join(t.xpath('//title/text()')))[:148];return out
def crawl(terms):
 cli=Client(9.1,allow=['www.viator.com'])
 for token in terms:
  f=Path('raw/program/v-'+token.replace('/','-')+'.json')
  if '/'in token:
   key,i=token.rsplit('/',1);url=read('raw/program/v-'+key.replace('/','-')+'.json')['urls'][int(i)]
   if '/tours/'in url:raise ValueError('expected index')
  else:url=prefix+chosen[token]
  o=cli.get(url,f,parse)
  if cli.blocks:break
  print(token,o.get('title','')[:61],len(o.get('urls',[])),flush=True)
def info(terms,mode):
 for k in terms:
  f=Path('raw/program/v-'+k.replace('/','-')+'.json')
  if not f.exists():continue
  d=read(f)
  print(k,d['title'][:45],len(d['urls']),len(d['offers']),len(d['pages']))
  print(' '.join(str(i)+'='+u.split('/')[-2][:48] for u,i in d[mode].items()))
if __name__=='__main__':
 if '--fetch'in sys.argv:crawl(sys.argv[2:])
 elif '--offers'in sys.argv:info(sys.argv[2:],'offers')
 else:info(sys.argv[1:],'pages')
