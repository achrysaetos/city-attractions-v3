from v2 import *
from rapidfuzz import process
import lxml.html as lh
from html import unescape
from urllib.parse import urljoin
def urls():
 return dict(l.strip().split(' ',1)for f in ('sgsources','checkgov','checkgov2','gov3')for l in open(f)if l.strip())
def hkofficial():
 out={}
 for n in ('hktbk','hkcul','hkout','hkarts','hkshop','hkfood','hkhero'):
  a=lh.fromstring(open('debug/'+n).read())
  for v in a.xpath('//script/text()'):
   if 'prepareDataContainer'not in v or '"entityType":"poi"' not in v:continue
   data=json.JSONDecoder().raw_decode(v[v.index('{'):])[0]
   for q in data['items']:
    if not q.get('id') or q['id']in out:continue
    out[q['id']]=dict(group=n,key=q['id'],name=clean(q['title']),lat=q.get('glat'),lon=q.get('glng'),address=q.get('addr'),url=q.get('pageUrl')or urls()[n],site=q.get('website'),alerts=str(q.get('notifications') or '')[:160])
 return list(out.values())
def sgofficial():
 s=open('debug/sgnea1').read().replace('\\"','"')
 li=json.JSONDecoder().raw_decode(s[s.find('"records":[')+10:])[0]
 out=[]
 for q in li:
  out.append(dict(group='Hawker',key='h'+q['id'],name=q['title'],lat=q['lat'],lon=q['lng'],address=q['address'],url=urls()['sgnea1'],site=None,alerts=q['messageNormal'],status=q['status'],upcoming=q['upcomingClosures']))
 a=lh.fromstring(open('debug/sgparks').read())
 for slug in sorted(set(z.split('#')[0]for z in a.xpath('//a/@href')if '/park-detail/'in z)):
  k=slug.split('/')[-1];name=k.replace('-',' ').title()
  out.append(dict(group='NParks',key=k,name=name,lat=None,lon=None,address='',url=urljoin(urls()['sgparks'],slug),site=None,alerts=''))
 for z in re.findall('<loc>(.+?)</loc>',open('debug/sgvisitxml').read()):
  if not re.search('neighbourhood/featured-neighbourhood/.+?/.+?/$',z):continue
  k=z.split('/')[-2]
  out.append(dict(group='Tourism',key=k,name=k.replace('-',' ').title(),url=z,lat=None,lon=None,address='',site=None,alerts=''))
 return out
def crosswalk(c):
 rows=hkofficial()if c=='hk'else sgofficial()
 dump(f'agents/hksg/{c}.gov.json',rows)
 d=get_sources(c);g,exc,chain=decisions(c)
 rr=choose(c,d);rn={x['key']:x for x in rr}
 names={k:norm(label(x['name'])) for k,x in d.items() if x['name']}
 strong=[];possible=[];none=[];closed=[]
 short=Counter()
 for a in rows:
  z=norm(label(a['name'])); y=re.search(r'\(([^)]+)\)',a['name'])
  matches={k:val for text in [z]+([norm(y[1])]if y else[]) for s,val,k in process.extract(text,names,scorer=fuzz.ratio,limit=8)}
  if a['lat']:
   for k,x in d.items():
    if x.get('lat') and abs(a['lat']-x['lat'])<.0009 and abs(a['lon']-x['lon'])<.0010:
     matches.setdefault(k,fuzz.ratio(z,names[k]))
  ranked=[]
  for k,m in matches.items():
   x=d[k]
   gap=distance((x['lat'],x['lon']),(a['lat'],a['lon'])) if a['lat']and x.get('lat') else 99999
   j=g.get(k,k)
   if gap>2500 and m<85:continue
   ranked.append((m+max(0,1-gap/200)*26+max(0,1-gap/1150)*6+(6 if j in rn else 0),gap,m,k,j))
  best=sorted(ranked,reverse=True)
  label1=f"{a['group']}|{a['name'][:49]}|{a['key']}"
  related=[]
  for _,gap,m,k,j in best[:4]:
   x=d[k];info=rn.get(j,x)
   cat=('pass'if info.get('qualified')else 'score'if j in rn else 'closed' if x.get('closed')else 'exc'if j in exc else 'check')
   related.append(f"{j}/{k} {cat} {x['name'][:30]} {info['r']}/{info['v']} {int(gap)}m {int(m)}%")
  msg=label1+'|'+ ' :: '.join(related[:3])
  if a.get('alerts'):closed.append(msg+'|'+a['alerts'])
  if best and best[0][2]>=86 and (best[0][1]<650 or best[0][2]>=95):
   strong.append(msg)
   short[(a['group'], 'yes' if rn.get(best[0][-1],{}).get('qualified')else 'no')]+=1
  elif best and (best[0][2]>=70 or best[0][1]<130):possible.append(msg)
  else:none.append(msg)
 for tag,li in [('hits',strong),('possible',possible),('unknown',none),('alerts',closed)]:
  Path('checks/'+c+'.gov.'+tag).write_text('\n'.join(li)+'\n')
 print(c,len(rows),len(strong),len(possible),len(none),len(closed),short,flush=True)
if __name__=='__main__':
 for c in sys.argv[1:]or['sg','hk']:crosswalk(c)
