"""For every same-key variant changing the pass/fail outcome, check the public place's own card.
These are sensitivity diagnostics. With no unambiguous dating of the underlying review counts
the frozen source is used consistently, even when an alternative would admit a memorable place.
A clear error of identity, closure or a corrupted field would require a documented correction.
"""
from public import *
from wl import wander,select
def extract(t):
 d=wander(t)['placePage']['data'];a=d['placeMetadata']
 x=select(a,'id name placeId address rating numRatings website permanentlyClosed businessStatus')
 x.update(select(d,'latitude longitude'))
 if not x.get('latitude') and isinstance(d.get('mapsPlace'),dict):x.update(select(d['mapsPlace'],'latitude longitude'))
 return dict(row=x,canonical=''.join(t.xpath('//link[@rel="canonical"]/@href')))
def run(fetch):
 client=Client(7)
 result=[]
 for c,k,ref,r,n,r1,n1,url,u in tsv('checks/compare-direct.tsv'):
  assert u.startswith('https://wanderlog.com/place/details/'+ref[1:]+'/')
  path=Path('raw/verify')/(c+'-'+ref+'-variant.json')
  obj=client.get(u,path,extract)if fetch else read(path)if path.exists()else{}
  row=obj.get('row',{});id0='w'+str(row.get('id'))
  title=row.get('name','-')
  pair=(row.get('rating',None),row.get('numRatings',None))
  state='Missing' if not obj else 'Unconfirmed' if id0!=ref or any(x is None for x in pair)else 'Main'if pair==(float(r),int(n))else'Alternative'if pair==(float(r1),int(n1))else'Other'
  close=row.get('businessStatus','');print(c,k,ref,title,*pair,state,close,flush=True)
  result.append(dict(c=c,key=k,ref=ref,r=float(r),n=int(n),rAlt=float(r1),nAlt=int(n1),guide=url,place=u,check=state,match=id0==ref,access=obj.get('accessed',''),rDirect=pair[0],nDirect=pair[1],status=close,label=title))
 write('checks/verified-alts.json',result)
if __name__=='__main__':run('--fetch'in sys.argv)
