from extract import *
from places import load,savetab,rows,place_map,knn
def michelin():
 all_rows=defaultdict(dict)
 for m in metas('guide.michelin.com'):
  u=m['url']
  if '/restaurants' not in u:continue
  d=tree(fetch(u)[1]);h=d.xpath('//a[contains(@href,"/restaurant/") and contains(@class,"image-wrapper")]');c=u.split('/')[3]
  for a in h:
   l=urljoin(u,a.get('href'))
   if '/'+c+'/' not in l:continue
   box=a.getparent().getparent();names=box.xpath('.//h3')
   if len(names)!=1:continue
   n=clean(names[0].text_content());s=clean(box.text_content()).split(n,1)[-1].strip()
   if len(s)>65:continue
   all_rows[c][l]=[n,l,s,u]
 for c,ds in all_rows.items():
  data=load(c);dc={d['key']:d for d in data};dm=place_map(data)
  out=[]
  for i,(n,l,s,u) in enumerate(sorted(ds.values()),1):
   mt=knn([n],dm,limit=1)
   if mt:k,r=mt[0];q=dc[k]['name'];st=dc[k]['state']
   else:k,r,q,st='-',0,'-','-'
   out.append([i,n,l,s,u,k,str(round(r)),q,st])
  savetab(c+'.m.tsv',out)
  print(c,len(out),Counter(r[-1] for r in out if int(r[-3])>=88))
def wrecord(u):
 d=tree(fetch(u)[1]);s=[s for s in d.xpath('//script/text()') if '__MOBX_STATE__' in s]
 if not s:return [],{}
 obj=json.JSONDecoder().raw_decode(s[0].split(' = ',1)[1])[0]
 dd=obj['placesListPage']['data']
 return dd.get('placeMetadata',[]),dd
def wseeds():
 slugs={'tw':'taipei','sg':'singapore','hk':'hong-kong'}
 for c in slugs:
  existing={q['key'] for d in load(c) for q in d['obs']};hidden={v['key'] for k,v,why in json.load(open('../screen/'+c+'.out.json'))}
  places={};prev=set(open(c+'.existing.wls').read().split())
  for m in metas('wanderlog.com'):
   u=m['url']
   if slugs[c] not in u or 'neighborhood' in u or re.search('hotel|hostel|car-rental|wedding|to-stay|bed-and-breakfast',u):continue
   raw,dd=wrecord(u)
   anchors={l.split('/details/')[1].split('/')[0]:l for n,l in links(u) if '/place/details/' in l and l.startswith('https://wanderlog.com/place/details/')}
   for p in raw:
    k='w'+str(p['id'])
    if k in existing or k in hidden or k in places:continue
    if not p.get('rating') or not p.get('numRatings') or p.get('permanentlyClosed'):continue
    link=anchors.get(str(p['id']),u)
    places[k]=dict(key=k,name=p['name'],cat=p['categories'],placeid=p.get('placeId',''),r=p['rating'],v=p['numRatings'],url=link,listpage=u,date=m['date'],kind='w',addr='',website=p.get('website',''),status=p.get('businessStatus',''),lat=None,lon=None,joint=k)
  json.dump(list(places.values()),open(c+'.wmissing.json','w'),indent=1,ensure_ascii=False)
  print(c,len(places),'Wanderlog additions',Counter(x['status'] for x in places.values()))
  for p in list(places.values())[:8]:print(' ',p['key'],p['name'][:45],p['r'],p['v'],p['url'][:78])
if __name__=='__main__':
 for act in sys.argv[1:]:globals()[act]()
