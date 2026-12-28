from public import *
from query import *
def inspect(c,ks):
 fn=Path('desk/'+c+'-ta-venue.json')
 cache=json.load(fn.open()) if fn.is_file() else {}
 kk={o['key']:o for x in pool(c) for o in x['obs'] if o['platform']=='t'}
 consecutive=0
 for k in ks:
  if k in cache or k not in kk:continue
  q=kk[k];u=q['url']
  try:
   r,x,d=get(u)
   if r.status_code==503:
    consecutive+=1
    print(k,'503',flush=True)
    if consecutive>=2:break
    time.sleep(4)
    continue
   else:consecutive=0
   if r.status_code==429:break
   info={'url':str(r.url),'date':today(),'status':r.status_code}
   if x is not None:
    s=norm(' '.join(x.xpath('//body//text()[not(ancestor::style or ancestor::script)]')))
    dates=re.findall(r'(?:Written |Reviewed |\b)(?:January|February|March|April|May|June|July|August|September|October|November|December) [0-9]{1,2}, (20[0-9]{2})',s)
    info['title']=' '.join(x.xpath('//title/text()'))[:130]
    info['years']=sorted(set(dates),reverse=True)[:3]
    info['labels']=list(set(re.findall(r'permanently closed|temporarily closed|closed until|duration.{0,35}|this listing has been|does not operate',s,re.I)))
    for js in x.xpath('//script[@type="application/ld+json"]/text()'):
     try:o=json.loads(js)
     except:continue
     if isinstance(o,dict) and o.get('address') or isinstance(o,dict) and o.get('aggregateRating'):
      info.update({j:o.get(j) for j in ['name','aggregateRating','address','geo','telephone','sameAs']})
   cache[k]=info
   fn.write_text(json.dumps(cache,ensure_ascii=False))
   print(k,info.get('status'),info.get('name'),str(info.get('address',''))[:130],info.get('years'),info.get('sameAs'),flush=True)
  except Exception as e: print(k,repr(e),flush=True)
  time.sleep(2.5)
if __name__=='__main__':inspect(sys.argv[1],sys.argv[2:])
