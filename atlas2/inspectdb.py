from finish import *
import itertools
def critpairs(c,data=None,n=420):
 rows=candidates(c,data or all_rows(c))[:n]
 keep={}
 for i,a in enumerate(rows):
  for b in rows[i+1:]:
   if not a['lat'] or not b['lat']:continue
   d=distance((a['lat'],a['lon']),(b['lat'],b['lon']))
   if d>1000 and not (a.get('ta') and str(a['ta'])==b['key'][1:] or b.get('ta') and str(b['ta'])==a['key'][1:]):continue
   sim=cmp(a,b)[1]
   if d<35 or (d<130 and sim>=48) or (d<280 and sim>=66) or sim>=86:
    print(a['key'], b['key'], '|', int(d),int(sim), (a.get('native') or a['name'])[:25],(b.get('native') or b['name'])[:25])
def missing(c,d=None,limit=300):
 rs=candidates(c,d or all_rows(c));g=get_guide(c)
 print('missing',c,len(rs),len([x for x in rs[:limit] if x['key'] not in g]),len(g))
 for x in rs[:limit]:
  if x['key'] not in g:print(x['key'],x.get('native') or x['name'][:55],x['area'])
def names(c,rr=None,mode='a',start=1,end=325,chars=43,other='a'):
 if rr is None:rr=candidates(c,all_rows(c))
 for i,a in enumerate(rr,1):
  if i<start or i>end:continue
  if mode!='a' and a['kind'] not in mode:continue
  print(a['key'],(a.get('native') or a['name'])[:chars],*((a['area'],) if 'a' in other else ()),*((' '.join(a.get('foods') or [])[:28],) if 'f' in other else ()),*((' '.join(a.get('cat') or [])[:33],) if 'c' in other else ()),*((a['v'],) if 'v' in other else ()),*((a['addr'][:37],) if 's' in other else ()))
if __name__=='__main__':
 c=sys.argv[1]
 m=sys.argv[2]
 if m=='pair':critpairs(c)
 elif m=='missing':missing(c)
 else:names(c,mode=m,start=int(sys.argv[3]),end=int(sys.argv[4]),other=sys.argv[5] if len(sys.argv)>5 else 'a')
