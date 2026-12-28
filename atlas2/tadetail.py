from rank import *
def taparse(t):
 places=[]
 for s in t.xpath('//script[@type="application/ld+json"]'):
  try:h=json.loads(s.text)
  except:continue
  if type(h)!=dict:continue
  for a in h.get('@graph')or [h]:
   if not isinstance(a,dict): continue
   a=a.get('mainEntity') or a
   if type(a)!=dict:continue
   q=select(a,'@type name address aggregateRating geo');q['about']=clean(a.get('description'))[:225]
   if q.get('name') or q.get('geo') or q.get('address'):places.append(q)
 return dict(places=places,title=" ".join(t.xpath('//title/text()'))[:106])
if __name__=='__main__':
 f=Fetch(5.5)
 for task in sys.argv[1:]:
  code,k=task.split(':')
  for a in ta_rows(code,'s'):
   if 't'+str(a['id'])==k:
    z=f.page('raw/ta/'+code+'/place/'+k+'.json',a['url'],taparse)
    print(utc(),code,k,str(z.get('places') or z.get('title'))[:510],flush=True)
  if f.fail>=2:sys.exit()
