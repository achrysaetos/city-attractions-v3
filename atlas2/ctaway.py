from ctforeign import *
CT.update(INTERNATIONAL)
G={'os':'os','ky':'ky','ty':'ty','sg':'sg','tw':'tw tpe kao nan tai','hk':'hk'}
levels={'os':6.24,'ky':6.31,'ty':6.55,'sg':6.6,'tw':6.99,'hk':6.15}
def field(c,k,n,f):
 lo=0;known=set()
 minr=150 if c in 'os ky ty sg hk' else 240
 for i in range(1,n+1):
  base=CTPATH+('sight/' if k=='s' else 'yougourmet/restaurantlist/')+CT[c]
  url=base+('' if i==1 else ('/s0-p' if k=='s' else '/p')+str(i))+'.html'
  o=f.page(f'raw/ct/{c}/{k}{i:03}.json',url,ct_list)
  if not o:continue
  a=[x for x in o['rows'] if x.get('poiId') and x.get('poiId') not in known]
  known.update(x['poiId'] for x in a)
  hi=[x for x in a if (x.get('commentCount') or 0)>=minr and (x.get('commentScore') or 0)>=4.3]
  if hi or i%4==0:print(utc(),c,k,i,len(a),len(hi),[(q.get('name') or q.get('poiName') or '')[:12] for q in hi[:3]],flush=True)
  lo=0 if hi else lo+1
  if lo>=4 or (not a and lo>=2):break
def loc(c,sc,f):
 pks={}
 for g in G[c].split():
  for a in ct_rows(g,'r'):
   if (a.get('commentCount') or 0)>=50 and (a.get('commentScore') or 0)>=4.3 and score(a['commentScore'],a['commentCount'],.2)>=sc:
    pks.setdefault(a['poiId'],(g,a))
 for pid,(g,a) in pks.items():
  result=f.page(ct_dfile(c,pid),ct_source(g,'r',a),ct_detail)
  q=result.get('record') or {}
  if len(pks)<5 or not q.get('googleCoord'):print(c,pid, q.get('name'),q.get('googleCoord'),q.get('gaodeCoord'),flush=True)
 print(c,'food verification',len(pks),flush=True)
def data(c):
 result={}
 for g in G[c].split():
  for k in ('s','r'):
   for a in ct_rows(g,k):
    pid=a['poiId'];z=None
    if pid in result:continue
    if k=='r':
     if not ct_dfile(c,pid).exists():continue
     o=load(ct_dfile(c,pid));b=o.get('record',{})
     if b.get('poiId')!=pid:continue
     loc=b.get('googleCoord') or {}
     co=(loc['lat'],loc['lon']) if loc.get('lat') else None
     if not co and b.get('baiduCoord') and c in ('hk','tw'):
      q=b['baiduCoord'];co=gcjwgs(*bdgcj(q['lat'],q['lon']))
     if b.get('commentCount') and b.get('commentScore'):rate=b;dt=o['accessed'][:10]
     else:rate=a;dt=a['date']
     name=b.get('ename') or b.get('name') or a['name']
     z=make(c,'c'+str(pid),name,rate.get('commentScore'),rate.get('commentCount'),co,'Ctrip',o['source'],a['catpage'],dt,b.get('cuisines') or [],k,addr=clean(b.get('address')),ctname=b.get('name'),foods=b.get('foods') or [],status=clean(b.get('openTime'))[:85],closed=bool(re.search(r'暂停营业|关闭|永久停|停止营业',b.get('openTime')or '')))
    else:
     q=a.get('coordinate',{}) or {}
     co=None
     if q.get('latitude'):
      xy=q['latitude'],q['longitude']
      if q.get('coordinateType')=='WGS84':co=xy
      if q.get('coordinateType')=='BD09':co=gcjwgs(*bdgcj(*xy))
     z=make(c,'c'+str(pid),a.get('poiName'),a.get('commentScore'),a.get('commentCount'),co,'Ctrip',a.get('detailUrl'),a['catpage'],a['date'],a.get('tagNameList') or [],k,addr='',ctname=a.get('poiName'),desc=a.get('shortFeatures',[]))
    if z:result[pid]=z
 return list(result.values())
def suggest(c):
 d=all_rows(c);D=[a for a in d.values() if a.get('lat') and a['key'][0] in 'wd' and not a.get('closed')]
 limit=levels[c]
 xs=rated([x for x in data(c) if qualifies(x,c) and get_score(x)>=limit and (x.get('off') or 0)<=700])
 print(c,len(xs),flush=True)
 for x in xs:
  if not x['lat']:print(x['key'],x['ctname'],'no pos');continue
  near=sorted([(int(distance((x['lat'],x['lon']),(a['lat'],a['lon']))),a['key'],a['name'][:23],a['r'],a['v']) for a in D if abs(x['lat']-a['lat'])<=.009 and abs(x['lon']-a['lon'])<=.013])
  print(x['key'],(x.get('ctname')or x['name'])[:22],x['r'],x['v'],x['area'],' '.join(' '.join(map(str,t)) for t in near[:2]))
if __name__=='__main__':
 f=Fetch(3.25)
 for c in sys.argv[1:]:
  if c.startswith('-'):suggest(c[1:]);continue
  for g in G[c].split():
   field(g,'s',28 if g in G else 7,f)
   if g in G and c!='tw' or g=='tpe':field(g,'r',18 if g=='hk' else 12,f)
  loc(c,levels[c],f)
  print('done',utc(),c,len(data(c)),flush=True)
