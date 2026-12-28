"""Extract public list cards and JSON-LD. Tabelog stays in culinary-context file only."""
from public import *
import zlib
cityid={'g298184':'ty','g298564':'ky','g298566':'os','130000':'ty','260000':'ky','270000':'os','tokyo':'ty','kyoto':'ky','osaka':'os'}
def city(url):
 return next((v for k,v in cityid.items() if k in url),'')
def val(node,xpath):
 v=node.xpath(xpath)
 return compact(v[0]) if v else ''
def capture(u,d):
 C=city(u)
 if not C:return
 if '/Attractions-g' in u:
  for x in tree(u).xpath('//article'):
   link=x.xpath('.//h3/ancestor::a[@href][1]')
   if not link: continue
   f=link[0].get('href')
   z=re.search('/(AttractionProductReview|Attraction_Review)-g[0-9]+-d([0-9]+)-',f)
   if not z:continue
   m=re.search(r'([0-5]\.\d)\s*[0-5](?:\.\d)? of 5 bubbles\s*\(([\d,]+)\)',compact(x))
   if not m:continue
   name=re.sub(r'^\d+\.\s*','',val(x,'.//h3'))
   tag=re.search('Activities-([a-z0-9-]+?)-[A-Z]',u)[1]
   tp='p' if z[1]=='AttractionProductReview' else 't'
   yield C,dict(key=tp+z[2],name=name,url=urljoin(u,f),r=float(m[1]),v=int(m[2].replace(',','')),cat=[tag],kind='s',source='Tripadvisor · activity' if tp=='p' else 'Tripadvisor',platform='t')
 elif '/kankou/' in u and '/spt_' not in u:
  t=tree(u)
  for x in t.xpath('//div[@class="item-info"]'):
   y=x.xpath('.//h3/a[contains(@href,"/spt_")]')
   if not y:continue
   n=y[0]; f=urljoin(u,n.get('href')).split('?')[0].split('#')[0]
   s=val(x,'.//*[contains(@class,"reviewPoint")]')
   v=val(x,'.//*[contains(@class,"reviewCount")]')
   m=re.search('([0-9,]+)件',v)
   if not m or not re.fullmatch('[0-5]\\.[0-9]',s):continue
   v=int(m[1].replace(',','')); s=float(s)
   area,_,cat=val(x,'.//p[@class="item-categories"]').partition('／')
   yield C,dict(key='j'+str(zlib.crc32(f.encode())),name=compact(n),url=f,r=s,v=v,cat=cat.split('、'),kind='s',native=compact(n),platform='j',source='Jalan',location=area)
 elif 'tabelog.com/' in u:
  for e in tree(u).xpath('//div[@class="list-rst__rst-data"]'):
   links=e.xpath('.//a[contains(@class,"list-rst__rst-name-target")]')
   if not links:continue
   n=links[0]
   f=urljoin(u,n.get('href'))
   key=f.rstrip('/').split('/')[-1]
   cat=val(e,'.//div[contains(@class,"list-rst__area-genre")]')
   v=val(e,'.//em[contains(@class,"list-rst__rvw-count-num")]')
   s=val(e,'.//span[contains(@class,"list-rst__rating-val")]')
   if not v or not s or not re.fullmatch(r'[0-9.]+',s):continue
   yield C,dict(key='Tabelog-'+key,name=compact(n),url=f,editorial_score=s,displayed_count=v,cat=cat,source='Tabelog · cuisine context only')
def run():
 from collections import Counter
 obs=defaultdict(dict)
 for h in ['www.jalan.net','www.tripadvisor.com','tabelog.com']:
  for u,d in sorted(urls_here(h)):
   if not paths(u)[1].exists():continue
   for C,q in capture(u,d):
    q.update(listpage=u,date=d['date'])
    if q['key'] not in obs[C]:obs[C][q['key']]=q
    elif q.get('url')!=obs[C][q['key']]['url'] and q['key'].startswith('j'): raise ValueError('Jalan key collision')
 for c in ['ty','ky','os']:
  orig=json.loads(Path(f'../screen/{c}.json').read_text())
  old={o['url']:r['key'] for r in orig for o in r['obs']}
  oldk={o['key']:r['key'] for r in orig for o in r['obs']}
  tab=[]; all=[]
  for o in obs[c].values():
   if o['key'].startswith('Tabelog'):tab.append(o);continue
   if o['url'] in old:o['linked']=old[o['url']]
   elif o['key'] in oldk:o['linked']=oldk[o['key']]
   all.append(o)
  all.sort(key=lambda x:(x['key'][0],-x['v']))
  print(c,len(tab),Counter(q['key'][0] for q in all),Counter(q['key'][0] for q in all if q['v']>=100 and 'linked' not in q))
  Path(f'{c}.tabelog.json').write_text(json.dumps(tab,ensure_ascii=False))
  Path(f'{c}.indexes.json').write_text(json.dumps(all,ensure_ascii=False))
  rows=[f"{o['key']} {o['r']} / {o['v']} {o['name']} ~ {','.join(o['cat'])[:50]}" for o in all if o['v']>=80 and not o.get('linked')]
  Path(f'{c}.new').write_text('\n'.join(rows)+'\n')
if __name__=='__main__':run()
