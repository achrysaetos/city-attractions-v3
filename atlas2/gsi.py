from rank import *
from urllib.parse import quote
import httpx
qs={
 'os':{'t33594973':'大阪市北区東天満1丁目4-2','t27736952':'大阪市北区本庄東1丁目18-2','t26799577':'大阪市北区堂山町4-17'},
 'ty':{'t33897562':'東京都新宿区大久保2丁目5-22','t26680560':'東京都新宿区歌舞伎町1丁目14-5','t32854602':'東京都台東区浅草2丁目6-11'}}
def gets(c,k,q):
 p=Path('raw/gsi/'+c+'-'+k+'.json')
 if p.exists():return load(p)
 u="https://msearch.gsi.go.jp/address-search/AddressSearch?q="+quote(q)
 if k=='t33594973':ret=load('debug/gsi1')
 else:
  time.sleep(3.7)
  r=httpx.get(u,timeout=12);r.raise_for_status();ret=r.json()
 x=dict(query=q,url=u,date=iso(),rows=ret);dump(p,x)
 return x
def commit(c,k,idx=0):
 a=load('raw/gsi/'+c+'-'+k+'.json')
 v=a['rows'][idx]
 lon,lat=v['geometry']['coordinates']
 p=Path('edits/'+c+'.pin');old={r.split('|')[0]:r for r in manual(c,'pin')}
 old[k]='|'.join([k,str(lat),str(lon),a['url'],'Address pin from the Geospatial Information Authority of Japan. Confirm the building entrance.'])
 p.write_text('\n'.join(old.values())+'\n')
if __name__=='__main__':
 for c,v in qs.items():
  for k,q in v.items():
   x=gets(c,k,q)
   print(c,k,q,[(a['properties']['title'],a['geometry'].get('coordinates')) for a in x['rows'][:2]],flush=True)
