from visitcheck import *
def related(c):
 known=set()
 for obj in read(c):
  for x in obj['more']:
   k='c'+str(x['poiId'])
   if k in known or not qualifies(x,c):continue
   known.add(k)
   yield k,x,obj
def pullfood(c,keys,f):
 for k,x,obj in related(c):
  if k not in keys or x['typ']!='RESTAURANT':continue
  p=ct_dfile(c,x['poiId']);url=ct_source(c,'r',x)
  doc=f.page(p,url,ct_detail);print(k,str(doc.get('record'))[:420])
def notes(c):
 keep=' '.join(manual(c,'signals')).split()
 arr=[]
 for k,x,obj in related(c):
  if k not in keep:continue
  a=x['name'];url=obj['source']+'#:~:text='+urllib.parse.quote(a,safe='')
  if x['typ'] in ('SHOP','SIGHT'):
   p=make(c,k,a,x['r'],x['v'],None,'Ctrip',url,obj['source'],obj['accessed'][:10],(['Shopping'] if x['typ']=='SHOP' else ['Attraction']),('p' if x['typ']=='SHOP' else 's'),addr='',native=a,ctpage=1005)
  else:
   path=ct_dfile(c,x['poiId'])
   if not path.exists():continue
   q=load(path);z=q.get('record') or {}
   if not z or z.get('poiId')!=x['poiId']:continue
   loc=z.get('gaodeCoord') or {}
   coords=gcjwgs(loc['lat'],loc['lon']) if loc.get('lat') else None
   p=make(c,k,z.get('ename') or a,z.get('commentScore') or x['r'],z.get('commentCount')or x['v'],coords,'Ctrip',q['source'],obj['source'],q['accessed'][:10],z.get('cuisines',[]),'r',addr=z.get('address')or'',native=z.get('name')or a,foods=z.get('foods')or[],ctpage=1005,status=z.get('openTime')or'')
  if p:arr.append(p)
 return arr
if __name__=='__main__':pullfood(sys.argv[1],sys.argv[2:],Fetch(4.5))
