from signals import *
def report(c,limit=0):
 d=all_rows(c);poi=load('geo/'+c+'-poi.json')
 candidates_here=candidates(c,d)
 cutoff=candidates_here[299]['base']-.055 if not limit else limit
 for a in sorted(shifts(c),key=get_score,reverse=True):
  if get_score(a)<cutoff:continue
  k='c'+str(a['poiId'])
  if a['typ']=='RESTAURANT':
   if not ct_dfile(c,a['poiId']).exists():print(k,a['name'][:20],'missing');continue
   r=load(ct_dfile(c,a['poiId'])).get('record') or {}
   print(k,r.get('name',a['name'])[:26],r.get('commentScore'),r.get('commentCount'),(r.get('openTime') or '?')[:20])
   continue
  pat=re.split('[（(·]',a['name'])[0].replace(CN[c],'')
  variants={pat,re.sub('商场|百货|购物艺术中心|购物中心|购物村|旗舰店','',pat)}
  variants={x.lower() for x in variants if len(x)>1}
  z=[(x['key'],x['name'][:15]) for x in d.values() if any(n in str(x.get('native') or x['name']).lower() for n in variants)]
  pins=[(v[0],v[3][:11]) for v in poi if any((x in (v[3]+' '+v[4]).lower() or v[3].lower() in x and len(v[3])>=3)for x in variants) and v[5]!='public_transport' and v[6] not in ('station','bus_stop')]
  print(k,a['name'][:23],str(z[:2]) if z else '',' '.join(i+' '+n for i,n in pins[:4]))
if __name__=='__main__':report(sys.argv[1],float(sys.argv[2]) if len(sys.argv)>2 else 0)
