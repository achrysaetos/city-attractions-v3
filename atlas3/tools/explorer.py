from top import *
import hashlib
def cp(c,k,group):
 return (L/(k+('.general' if group else '')+'.json'))
def examine(t):
 d=directories(t)
 samples=[]
 cards=t.xpath('//article[@data-place-card]')
 if cards:
  sample=cards[0]
  samples=[sorted(sample.attrib),sorted({g for q in sample.iter() for g in q.attrib if re.search('data-|longitude|latitude|itemprop|geo',g)})]
 v=[]
 for s in t.xpath('//script[@type="application/ld+json"]'):
  try:h=json.loads(s.text)
  except:continue
  v.append([list(h)[:10]if type(h)==dict else str(type(h)), 'latitude'in s.text])
 d.update(schema=v,card=samples)
 return d
def run():
 f=Client(5.5);todo=['ky','os','tw','hk','sg','sz','sh','bj','ty']
 for i in range(max(len(parts[c]) for c in parts)+1):
  for c in sorted(parts,key=lambda c:c=='ty'):
   ts=list(tops(c))
   if i>=len(ts):continue
   k,url=ts[i]
   if not cp(c,k,True).exists():
    a=f.get(base+'/countries/'+url+'/all?scope=general',cp(c,k,True),examine)
    if not a and i>=13:break
   if f.blocks:return
 for slug,scope in [('~Shopping',True),('~Entertainment',False),('@market',False),('~Shopping',False),('~Things+to+do',False),('~Entertainment',True),('@performing_arts_theater',False),('@historical_landmark',False),('@amusement_park',False),('@live_music_venue',False),('@shopping_center',True),('@tea_store',True),('@gift_shop',True),('@stationery_store',True),('@book_store',True),('@craft_store',True),('@video_arcade',False),('@amusement_center',False),('@night_market',False),('@traditional_market',False),('@hawker_centre',False),('@tourist_attraction',False),('@art_gallery',False),('@garden',False),('@scenic_spot',False),('@sauna',False),('@sushi_restaurant',False),('@food_court',False)]:
  for c in todo:
   if c in cn and not slug in ['~Shopping','~Entertainment','~Things+to+do','@market']:continue
   ts=list(tops(c))
   if slug=='~Shopping'and scope:ts=ts[:1]+ts[1:14 if c=='ty'else None]
   else:ts=ts[:1]
   for k,rooturl in ts:
    p=cp(c,k,scope)
    if not p.exists():continue
    meta=read(p)
    u=next((u for n,u in meta['links'] if u.split('?')[0].endswith('/'+slug)),None)
    if not u:continue
    q=urljoin(base,u)
    outpath=(D/(k+'_'+slug.strip('~@')+('_local'if scope else '')+'.json'))
    res=f.get(q,outpath,examine)
    if f.blocks:return
    if res:print(k,len(res['rows']),res['title'][:100],flush=True)
if __name__=='__main__':run()
