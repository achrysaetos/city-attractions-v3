"""Read-only archive comparison. Does not replace same-platform records."""
from pathlib import Path
import sys,os,json,csv
from collections import Counter,defaultdict
B=Path(__file__).resolve().parent
os.chdir(B.parents[1]);sys.path[:0]=['.','tools']
from remainder import more,older,fresh,evaluate
def j(p):
    return json.loads(Path(p).read_text())
def scan(c):
    sources=[
      ('d','raw/directory/'+c),('d','raw/stores/'+c),('d','raw/links/'+c),
      ('w','raw/neighborhood/'+c),('w','../atlas2/raw/wl/'+c+'/'),
      ('t','../atlas2/raw/ta/'+c+'/'),('c','../atlas2/raw/ct/'+c+'/'),
      ('d','raw/ward/'+c),('d','../atlas2/raw/top/'+c+'/')]
    for p,g in sources:
      for fname in sorted(Path().glob(g+'*.json')):
        z=j(fname)
        for r in z.get('rows',[]):
          k=r.get('poiId' if p=='c'else 'id')
          if not (k and r.get('name')):continue
          rat,v = {
             'w':('rating','numRatings'),'d':('r','v'),'t':('rating','numRatings'),'c':('commentScore','commentCount')}[p]
          x=dict(key=p+str(k),name=r['name'],placeid=r.get('placeId')or'',r=r.get(rat),v=r.get(v),cat=r.get('category')or ' / '.join(map(str,r.get('categories')or[])),addr=r.get('address')or'',src=str(fname),lst=z.get('url',''),date=z.get('accessed','')[:10])
          if x['r']and x['v']:yield x
          if p=='w' and r.get('tripadvisorLocationId') and r.get('tripadvisorNumRatings')and r.get('tripadvisorRating'):
              y=x.copy();y.update(key='t'+str(r['tripadvisorLocationId']),r=r['tripadvisorRating'],v=r['tripadvisorNumRatings'],placeid='',ref=x['key']);yield y

def unrecorded(c):
    k0 = j('archive/'+c+'.json')['records']
    ca=j('candidate/'+c+'.json')
    obs=k0+[v for row in ca for v in row['obs']]+[v for _,v,*_ in j('candidate/'+c+'.out.json')]
    seen={v['key']for v in obs}|{z['key']for z in ca}
    placeids={v.get('placeid')for v in obs}
    d={}
    for x in scan(c):
        if x['key'] in seen or x['placeid']and x['placeid']in placeids:continue
        d.setdefault(x['key'],x)
    return d
if __name__=='__main__':
  for c in ('ky','os'):
    z=unrecorded(c);mr=more(c)
    print(c,len(z),Counter(k[0]for k in z),len(mr))
    beyond=[x for k,x in z.items()if k not in mr and x['v']>=100]
    print('Outside earlier screen',len(beyond),Counter(x['key'][0]for x in beyond))
    print('Have standalone path',Counter(x['key'][0] for x in beyond if any(evaluate(c,q,[x])['band']for q in 'AFSRE')))
    (B/(c+'.audit.json')).write_text(json.dumps(z,ensure_ascii=False,indent=1)+'\n')
