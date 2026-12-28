from recs import *
def collectshops(c):
 allr=[]
 for x in read(c,'p'):
  if not x.get('detailUrl'):continue
  area_id=re.search('[0-9]+',CT[c])[0]
  if '/shopping/'+area_id+'/' not in x['detailUrl'] and '/shopping/'+CT[c]+'/' not in x['detailUrl']:continue
  name=x['name']
  link=x['catpage']+'#:~:text='+urllib.parse.quote(name,safe='')
  a=make(c,'c'+str(x['poiId']),name,x['commentScore'],x['commentCount'],None,'Ctrip',link,x['catpage'],x['date'],['Shopping'],'p',addr='',native=name,ctpage=1003,near=x.get('dist'))
  if a:allr.append(a)
 return allr
def findshop(c,k):
 raw=load('geo/'+c+'-poi.json')
 obs=web_records(c)
 for a in sorted([z for z in collectshops(c) if qualifies(z,c)],key=lambda q:-get_score(q)):
  n=a['name'];pat=re.split('[（(·]',n)[0].replace(CN[c],'')
  print(a['key'],a['name'],a['r'],a['v'],end='  ')
  has=[v for v in raw if (pat in v[3] or v[3] in pat and len(v[3])>2) and v[5] not in ('station','place')]
  if len(has)>4:has=sorted(has,key=lambda z:(-fuzz.ratio(z[3],pat),abs(len(z[3])-len(pat))))[:3]
  print('  '.join(v[0]+' '+v[3][:15]+' '+str(which_area(c,*v[1:3])[0]) for v in has))
if __name__=='__main__':
 for c in sys.argv[1:]:findshop(c,0)
