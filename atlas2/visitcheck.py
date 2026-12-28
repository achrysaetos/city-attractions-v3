from rank import *
def facts(t):
 q=mobile(t);a=q['record']
 p=nextjs(t)['initialState']
 q['more']=[]
 for v in (p.get('templateInfo') or {}).get('relatedRecTemplate',[]):
  for m in v.get('moduleList',[]):
   for j in m.get('relatedSuggestModule',{}).get('subModuleList',[]):
    if j.get('type') not in ('RESTAURANT','SIGHT','SHOP'):continue
    for x in j.get('itemList',[]):
     if x.get('score') and x.get('commentCount'):
      try:
       q['more'].append(dict(typ=j['type'],poiId=x['poiId'],name=x['name'],r=float(x['score']),v=int(x['commentCount']),url=(x.get('detailUrl') or '').split('?')[0]))
      except:continue
 return dict(record=a,more=q['more'])
def file(c,k):return Path(f'raw/ct/{c}/status/{k}.json')
def read(c):
 for p in Path(f'raw/ct/{c}/status').glob('*.json'): yield load(p)
def shifts(c):
 d=all_rows(c);seen=set()
 for obj in read(c):
  for x in obj['more']:
   k='c'+str(x['poiId'])
   if k in d or k in seen or not qualifies(x,c):continue
   seen.add(k)
   yield x
def gather(c,f):
 d=all_rows(c);rr=candidates(c,d)
 relevant={k for a in rr[:348] for k in a['evidence']}
 q=[(k,a) for k,a in d.items() if k[0]=='c' and a['kind']=='s' and (k in relevant or (a['v']>=120 and (a['r']>=4.3 or not a.get('lat')))) and 'sight/' in a['url']]
 q.sort(key=lambda x:(x[0] not in relevant,-x[1]['v']))
 print(utc(),c,len(q),flush=True)
 for i,(k,a) in enumerate(q):
  z=re.search('/([0-9]+)[.]html',a['url'])
  if not z:continue
  src='https://gs.ctrip.com/html5/you/sight/'+CT[c]+'/'+z[1]+'.html'
  ref=file(c,k)
  old=mob_file(c,z[1])
  if old.exists():
   if not ref.exists():dump(ref,dict(load(old),more=[]))
   continue
  out=f.page(ref,src,facts,'shidumb' if z[1]=='1751421' else None)
  row=out.get('record') or {}
  if not row or str(row.get('poiId'))!=k[1:]:
   print('bad',k,src,flush=True);continue
  if i%15==0 or row.get('openStatusType',0) not in [0,1,2,3,None] or re.search('恢复|暂停|即将开放|关闭|停业|装修|歇业',str(row.get('openStatus')).strip()):
   print(utc(),c,i,k,row.get('poiName'),row.get('openStatusType'),row.get('openStatus'),str(row.get('openTime'))[:34],flush=True)
 print('more',[(x['typ'],x['name']) for x in shifts(c)][:20],flush=True)
if __name__=='__main__':
 f=Fetch(3.5)
 for c in sys.argv[1:]:gather(c,f)
