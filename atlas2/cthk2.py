from ctaway import *
f=Fetch(10.5)
missing=[]
for c in ('sg','hk'):
 for x in ct_rows(c,'r'):
  if (x.get('commentCount') or 0)>=45 and not ct_dfile(c,x['poiId']).exists():missing.append((c,x))
print(len(missing),'targets',flush=True)
for i,(c,x)in enumerate(sorted(missing,key=lambda a:-a[1]['commentCount'])):
 o=f.page(ct_dfile(c,x['poiId']),ct_source(c,'r',x),ct_detail)
 a=o.get('record')or{}
 print(i,c,x['poiId'],a.get('name'),a.get('commentScore'),a.get('commentCount'),bool(a.get('googleCoord')),flush=True)
 if f.fail>=2:break
