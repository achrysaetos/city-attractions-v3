import sys, os, concurrent.futures, httpx, re
def probe(kv):
 k,url=kv.split(' ',1)
 try:
  r=httpx.get(url,follow_redirects=True,timeout=20)
  print(k,r.status_code,len(r.content),str(r.url)[:130],str(re.findall(r'<title[^>]*>([^<]{0,200})',r.text,re.I)[:1])[:160] if len(r.content)>500 else r.text[:160],r.headers.get('date'),flush=True)
  if len(r.content)>20:open('debug/'+k,'wb').write(r.content)
 except Exception as e:print(k,str(e)[:180],flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(probe,[x.strip() for x in sys.stdin if x.strip()]))
