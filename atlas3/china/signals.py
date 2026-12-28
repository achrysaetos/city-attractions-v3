from public import *
from query import *
def assess(c,ks):
 for k in ks:
  z=record(c,k)
  if not z:continue
  q=next((q for q in z['obs'] if q['key']==k),z['obs'][0])
  u=q['url']
  time.sleep(2)
  try:
   r,x,d=get(u)
   print(k,r.url,r.status_code,today(),flush=True)
   if r.status_code in [503,429]:break
   if x is None:continue
   bs=norm(' '.join(x.xpath('//body//text()[not(ancestor::style or ancestor::script)]')))
   b=bs.split('Share Save')[-1] if 'Share Save' in bs else bs
   pat=r'camera|building|depart\w+|plaza|old town|temple|shop\w*|arts|skyline|bund|skyscraper|market|Oriental Pearl|tower|fountain|bridge|trees|Moganshan|Nanjing|Huangpu|tea\b|store|mall|clock|divers\w+|on display|viewpoint|art.deco|stairs|gallery|fabrics?|closed|(^|\s)1000\b|park|river|creek|old|[A-Za-z]{3,20}\s+Road|[\u4e00-\u9fff]{3,30}'
   hits={}
   for m in re.finditer(pat,b,re.I):
    w=m[0].lower().strip()
    hits[w]=hits.get(w,0)+1
   print(', '.join(f'{x} {n}' for x,n in sorted(hits.items(),key=lambda p:-p[1])[:30]),flush=True)
   n=0
   for m in re.finditer(r'oriental pearl|east nanjing|nanjing west|1000.+?trees|dai[wm][^ ]{2,6}|changle|印花|Tongren|Fuxing|invisible|Su.?zhou|old town|Hankou|\brenmin\b|Peoples? Square|Yuyuan|Shikumen|Huangpi|Huaihai|Moganshan|Sheshan|Hubei|Wujiang|Chen Yi|Tianjin|Aegean|Yuanming|Avenue|[0-9]{2,4} [a-z]+ Rd|[0-9]+ tree|BFC|fosun|closed|no longer',b,re.I):
    print(b[max(m.start()-31,0):m.start()+75],flush=True)
    n+=1
    if n>=4:break
  except Exception as e: print(k,repr(e),flush=True)
if __name__=='__main__':assess(sys.argv[1],sys.argv[2:])
