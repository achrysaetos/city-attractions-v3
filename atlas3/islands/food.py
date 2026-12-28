from review import *
import math
def near(u,d):
 return int(math.hypot((u['lat']-d['lat'])*111000,(u['lon']-d['lon'])*111000*math.cos(math.radians(d['lat']))))
def mic(c):
 guide=json.load(open(c+'.michelin.json'))
 mt={u:'m'+i for i,n,u,*other in rows(c+'.m.tsv')}
 return {mt[o['url']]:o for o in guide if o.get('local_page',True) and o.get('lat') and o['url']in mt}
def match(c,values,s=45):
 mm=mic(c);o={}
 for d in values:
  if not d.get('lat'):continue
  p=[(near(v,d),k,v['name'])for k,v in mm.items() if abs(v['lat']-d['lat'])<.0015 and near(v,d)<=s]
  if p:o[d['key']]=sorted(p)
 return o
def fmt(c,pat='',state='Review',typ='F',mode=0):
 dd=load(c);p,r=coverage(c);seeds={k:i for i,keys,n in rows(c+'.challenge.tsv')for k in keys.split()}
 mm=mic(c)
 data={d['key']:d for d in dd if d['g'] in typ and (state=='*' or d['state']==state) and (os.getenv('ALL') or d['key'] not in p and d['key'] not in r)}
 filt=lambda d:' '.join(d['alt']+d['tags']+[d['area'],d['key']])
 if pat:data={k:d for k,d in data.items() if re.search(pat,filt(d),re.I)}
 mp=match(c,data.values(),int(os.getenv('S',35)))
 if os.getenv('NEAR'): data={k:d for k,d in data.items() if k in mp}
 if os.getenv('SEED'): data={k:d for k,d in data.items()if k in seeds}
 order=os.getenv('ORDER','name')
 ks=sorted(data,key=lambda k:{'name':data[k]['name'].lower(),'tag':(data[k]['tags']+['zzzz'])[0].lower(),'key':k,'rate':-data[k]['v'],'area':data[k]['area'],'seed':int(seeds.get(k,9000))}.get(order))
 doc=docmap(c);i=0
 for k in ks[int(os.getenv('START',0)):int(os.getenv('END',1000))]:
  d=data[k];n=qnames(d);i+=1
  cat=(d['tags']+['-'])[0].replace(' restaurant','').replace('Restaurant','Rest')
  f='/' if k in seeds else ' '
  if mode==0: print(k,f+n[:40])
  if mode==1: print(k,f+n[:51],d['area'][:4],cat[:23],*( [mp[k][0][1]] if mp.get(k) else []))
  if mode==2: print(k,f+n[:43],d['r'],d['v'],cat[:28],d['area'][:5], ' '.join('%s:%s/%sm%s'%(key,short[:22],m,'+' if fetch(doc[key])[0].get('code')==200 else '?')for m,key,short in mp.get(k,[])[:3]))
  if mode==3: print(k,f+n[:53],d['r'],d['v'],d['state'],d['area'],cat[:19],d['addr'][:75])
 print(len(ks),'total')
if __name__=='__main__':
 c,*args=sys.argv[1:];fmt(c,os.getenv('PAT',''),*args,mode=int(os.getenv('D',0)))
