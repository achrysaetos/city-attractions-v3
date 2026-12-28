from visitcheck import *
def more(f,c,limit=80):
 d=all_rows(c)
 q=[(k,a) for k,a in d.items() if k.startswith('c') and a['kind']=='s' and (a['v']>=15) and 'sight/' in a['url'] and not file(c,k).exists()]
 q.sort(key=lambda p:-p[1]['v'])
 print(c,len(q),flush=True)
 for i,(k,a) in enumerate(q[:limit]):
  z=re.search('/([0-9]+)[.]html',a['url'])
  if not z:continue
  url='https://gs.ctrip.com/html5/you/sight/'+CT[c]+'/'+z[1]+'.html'
  out=f.page(file(c,k),url,facts)
  row=out.get('record') or {}
  if not row or str(row.get('poiId'))!=k[1:]:print('bad',k,flush=True);continue
  if i%10==0:print(utc(),c,i,k,row.get('poiName'),len(out['more']),flush=True)
 print('extra',[(x['poiId'],x['typ'],x['name'],x['v'])for x in shifts(c)][:55],flush=True)
if __name__=='__main__':more(Fetch(4.2),'sz')
