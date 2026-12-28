import httpx,lxml.html,concurrent.futures as cx,json,time,re,argparse,sys
from urllib.parse import urlsplit
def get(url):
 r=httpx.get(url,follow_redirects=True,timeout=16)
 if r.status_code!=200: return r,None,None
 try: root=lxml.html.fromstring(r.content.decode('utf8','ignore'))
 except: return r,None,None
 data=root.xpath('//script[@id="__NEXT_DATA__"]/text()')
 if data:
  data=json.loads(data[0])['props']['pageProps']
 return r,root,data
def run(url):
 try:
  r,root,data=get(url)
  if r.status_code!=200: return (url,r.status_code)
  if 'robots' in url: return (url,r.status_code,r.text[:1500] if '<!DOCTYPE' not in r.text else 'n/a')
  if root==None:return (url, 'empty')
  return (url,r.status_code,str(r.url),len(r.content),root.xpath('//title/text()'),list(data),str(data)[:180],[(t.get('href'),''.join(t.itertext())[:18]) for t in root.xpath('//a[@href]') if t.get('href') and any(s in t.get('href').lower() for s in ['travel','tour','life','exp','visit','shop','sight','piao'])][:6])
 except Exception as e: return (url,str(e))
if __name__=='__main__':
 for x in cx.ThreadPoolExecutor(5).map(run,sys.argv[1:]):print(x,flush=True)
