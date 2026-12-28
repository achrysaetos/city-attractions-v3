from rank import *
from finish import SOURCES
from pathlib import Path
import json
S={
'sh': 'c79193 t8706093',
'ty':'w480326 w80022 w115117 t33441706',
'ky':'w19787 w19795 w19789',
'os':'w55973 w37316 w865',
'sz':'t27507270 t25196015',
'bj':'c76671 t3512206',
'tw':'w79397 w117389 w79819',
'hk':'w445715 w449305 w121626',
'sg':'w7156270 w115071 w4397564'
}
out=[]
for c,li in S.items():
 d=all_rows(c)
 groups,ex,ch=decisions(c)
 pool={x['key'] for x in candidates(c,d)}
 included=load('data/'+c+'_final.json')
 for k in li.split():
  x=d[k];r=x['r'];n=x['v']
  assert x['lat'] and (x.get('off')or 0)<500 and not x.get('closed') and not qualifies(x,c)
  assert groups.get(k,k) not in pool|ex.keys()|ch.keys()
  assert x['date']=='2026-12-26'
  nm={'w480326':'Tsukiji Outer Market','w868':'Abeno Harukas','w79397':'Ningxia Night Market, Taipei','w19789':'Kyoto International Manga Museum'}.get(k,x['name'])
  assert all(x['url'] not in [v['url'] for v in t['sources']] for t in included)
  print(c,k,nm[:42],r,n,[y['name'] for y in included if (abs(y['lat']-x['lat'])+abs(y['lon']-x['lon']))<.0006 or norm(nm)==norm(y['name'])],flush=True)
  out.append(dict(id=c+'-'+k,city=CITIES[c],name=nm,s=[dict(r=r,n=n,u=x['url'],src=SOURCES[k[0]],count=f'{n:,}',nm=x['name'])],status='Below 4.3'if r<4.3 else 'Under 50 reviews',pos=0))
Path('checks/missed.json').write_text(json.dumps(out,ensure_ascii=False))

