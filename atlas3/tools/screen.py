import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.rule import *
os.chdir(root.parent/'atlas2');sys.path.insert(1,'.')
from geography import which_area, bounds, distance
import hashlib,math
SOURCE={'c':'Ctrip','w':'Google via Wanderlog','d':'Google via Top-Rated.Online','t':'Tripadvisor','j':'Jalan'}
def filepath(c,ext,prefix='new'):return root/prefix/f'{c}.{ext}'
def manual(c,suff,part='all'):
 if part=='archive':return []
 return [x for p in ([teamfile(c,suff),filepath(c,suff),filepath(c,suff,'staging')] if part=='all'else[filepath(c,suff)]) for x in tsv(p)]
def pinready(c,a):return a.get('lat') and a.get('lon')and a.get('off',0)<=(0 if c=='tw'else 500)
def get(c,mode='all'):
 arch=read(root/'archive'/f'{c}.json')
 a={x['key']:x for x in arch['records']};audit=[]
 for o in a.values():o['batch']='archive'
 extra=([teamfile(c,'add.json'),filepath(c,'add.json'),filepath(c,'amend.json'),filepath(c,'add.json','staging')] if mode=='all' else [filepath(c,'add.json'),filepath(c,'amend.json')]if mode=='root'else [])
 links=[]
 for pp in extra:
  if not pp.exists():continue
  for z in read(pp):
   if not z.get('r') or not z.get('v'):continue
   k=z['key']
   if z.get('joint') and z['joint']!=k:links.append([z['joint'],k])
   if k in a and (not z.get('replace')and (a[k].get('lat') or not z.get('lat') or not z.get('lon'))):
    audit.append((k,'same source',z['name']));continue
   src=z.get('source') or SOURCE[k[0]]
   assert 0<z['r']<=5.0 and z['v']>0 and z.get('date') and z.get('name') and z.get('url'),z
   z.setdefault('listpage',z['url'])
   z.update(source=src,platform=z.get('platform') or ('g'if k[0]in 'wd' else k[0]),batch='new' if k not in a else 'refreshed')
   z.setdefault('joint',k)
   if z.get('lat') and z.get('lon'):
    z['area'],z['off']=which_area(c,z['lat'],z['lon'])
   else:z.update(lat=None,lon=None,area=None,off=None)
   a[k]=z
 for vals in manual(c,'status.tsv',mode):
  k,status,url,note=vals
  if k in a:a[k].update(closed=status=='closed',recheck=url,rechecknote=note)
 for vals in manual(c,'rename.tsv',mode):
  k,n=vals
  if k in a:a[k].update(joint=n)
 groups={k:x.get('joint') or k for k,x in a.items()}
 def merge(keys):
  roots={groups.get(k,k)for k in keys}|set(keys);first=keys[0]
  for u,v in list(groups.items()):
   if v in roots or u in roots:groups[u]=first
 bucket=defaultdict(list)
 for k,z in a.items():
  if z.get('placeid')and z['platform']=='g':bucket[z['placeid']].append(k)
 for keys in bucket.values():
  if len(set(groups[k]for k in keys))<=1:continue
  main=min(keys,key=lambda k:(a[k]['batch']!='archive',k))
  merge([groups[main],*keys])
 for v in links:merge([groups.get(v[0],v[0]),*v])
 for v in manual(c,'join.tsv',mode):merge(v)
 pin=arch['pin'];addr=arch['addr'];anchors=arch['anchor'];ward=arch['ward'];B=defaultdict(list)
 for v in manual(c,'pins.tsv',mode):
  k,lat,lon,url,reason=v[:5];pin[k]=[lat,lon,url,reason]
 for v in manual(c,'address.tsv',mode):addr[v[0]]=v[1]
 for k,area,url,note in manual(c,'ward.tsv',mode):
  assert area in bounds(c)and url.startswith('https://')and note
  ward[k]=area
 overrides={k:g for row in manual(c,'types.tsv',mode) for k in row[0].split()for g in row[1:2]}
 for k,x in a.items():B[groups[k]].append(x)
 out=[];ex=[];all0=[]
 for key,pool in B.items():
  eligible=[];used={}
  for o in pool:
   if o.get('closed'):ex.append([key,o,'Closure flag']);continue
   if o.get('lat') and not pinready(c,o)and o['key']not in pin and key not in pin:
    ex.append([key,o,'Outside']);continue
   eligible.append(o)
  if not eligible:continue
  for o in sorted(eligible,key=lambda x:(-x['v'],x['key'])):
   k=o['platform']
   if k not in used:used[k]=o
   elif o.get('placeid')and used[k].get('placeid')==o['placeid']and used[k].get('printed') and not o.get('printed') and o['key'][0]=='w':
    ex.append([key,used[k],'Duplicate']);used[k]=o
   else:ex.append([key,o,'Duplicate'])
  obs=sorted(used.values(),key=lambda x:(-x['v'],x['key']))
  top=obs[0]
  gp=sorted(eligible,key=lambda o:(not o.get('lat'), ('cwdtjz' if c in cn else 'wdctjz').find(o['key'][0]), -o['v'], o['key']))
  loc=gp[0];xy=loc.get('lat'),loc.get('lon');proof=loc['url'];pinnote=''
  if key in anchors and a.get(anchors[key],{}).get('lat'):
   other=a[anchors[key]]
   xy=other['lat'],other['lon'];proof=other['url'];pinnote='Access point'
  if key in pin:
   d=pin[key];xy=float(d[0]),float(d[1]);proof=d[2];pinnote=d[3]if len(d)>3 else 'Visit point'
  area,off=which_area(c,*xy)if xy[0]and xy[1]else('',None)
  if xy[0]and key in ward:area=ward[key]
  if xy[0] and off>(0 if c=='tw'else 500):
   for x in obs:ex.append([key,x,'Outside'])
   continue
  cat=types(obs);g=overrides.get(key,cat)
  tags=list(dict.fromkeys(clean(z) for o in eligible for z in (o.get('cat')or[]) if z))
  def field(x):return next((o[x]for o in gp if o.get(x)), '')
  alt=list(dict.fromkeys(y for o in obs for y in [o['name'],o.get('native')]if y))
  v=top['v'];r=top['r'];n=top['name'];native=field('native')or next((t for t in alt if re.search('[\u3040-\u9fff]',t)),'')
  prod=dict(city=c,key=key,name=n,native=native,alt=alt,tags=tags,area=area,off=off,addr=clean(addr.get(key)or field('addr')),lat=xy[0],lon=xy[1],proof=proof if xy[0]else'',pinnote=pinnote,placeid=field('placeid')if key not in addr else '',web=field('website'),g=g,auto=cat,r=r,v=v,source=top['source'],url=top['url'],obs=obs)
  if not prod['lat'] or not prod['lon']:prod['area']=''
  sub={g1:evaluate(c,g1,obs)for g1 in CODES}
  test=sub.get(g) or evaluate(c,g,obs)
  prod.update({k:val for k,val in test.items()if k not in ('issues','r','n')})
  prod['allowed']=''.join(i for i in CODES if sub[i]['band'])
  prod['state']='Unlocated'if not xy[0]else 'Scope'if g=='X'else 'Review'if prod['band']else'Below'
  if g=='X':prod['q']=sub['A']['q']
  if prod['state']=='Unlocated':prod['reason']='No reliable visit pin.'
  out.append(prod)
  for x in obs:all0.append(x['key'])
 assert len(set(all0))==len(all0)and len(set(all0+[o['key']for _,o,t in ex]))==len(a)==len(all0)+len(ex)
 out.sort(key=lambda z:hashlib.sha256((c+'-atlas-v3-'+z['key']).encode()).digest())
 return out,ex,audit
def export(c,mode='all',target='screen'):
 s,x,au=get(c,mode)
 dst=root/target
 write(dst/(c+'.json'),s);write(dst/(c+'.out.json'),x);write(dst/(c+'.duplicates.json'),au)
 head='key g band allowed name native area stars reviews combined state tags alt addr lat lon source url reason'.split()
 table=['\t'.join(head)]
 for o in s:
  t={**o,'combined':round(o['q'],4),'tags':' / '.join(o['tags']),'alt':' / '.join(o['alt']),'stars':o['r'],'reviews':o['v']}
  table.append('\t'.join(clean(t.get(i))or'-' for i in head))
 (dst/(c+'.tsv')).write_text('\n'.join(table)+'\n')
 print(c,len(s),len(x),'rated',sum(len(o['obs'])for o in s),'gates',Counter(o['state']for o in s),'review',Counter(o['g']for o in s if o['state']=='Review'),flush=True)
 if mode=='archive':
  a=read(root/'archive'/f'{c}.json')['records']
  by=defaultdict(list)
  for z in a:
   if pinready(c,z)and not z.get('closed'):by[z['joint']].append(z['v'])
  p=sorted(max(q)for q in by.values())
  k=p[round(.6*(len(p)-1))];b=min(1000,max(100,round(k/100)*100))
  assert b==P['scales'][c],(c,b,k)
  write(root/'calibration'/f'{c}.json',dict(n=len(p),raw=k,B=b,freq=Counter(p)))
if __name__=='__main__':
 for c in sys.argv[2:]or names:export(c,sys.argv[1])
