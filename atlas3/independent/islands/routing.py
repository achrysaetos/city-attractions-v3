from small import *
def generate(c):
 q=Q(c);refs0=fr(c)
 src=[s.split(maxsplit=3)for s in Path(c+'.routes').read_text().splitlines()if s.strip()]
 ids={r[2]for r in src}
 spots={r[0]:r for a in [q.rail,q.entry,q.poi,q.cross]for r in a if r[0]in ids}
 out=[];pins=[]
 for i,tag,node,why in src:
  r=refs0[int(i)];k=r[0]
  dest=spots[node]
  distance=loc(q.pins[k],dest[1:3])
  if tag=='Pin':
   geom={'n':'node','w':'way','r':'relation'}[node[0]]
   pins.append([k,*dest[1:3],f'https://www.openstreetmap.org/{geom}/{node[1:]}',why])
  else:out.append([k,tag,why,*dest[1:3],node])
  print(i,k,node,distance,dest[3][:69])
 if pins:write(c+'.pins.tsv',pins)
 if out:write(c+'.start.tsv',out)
if __name__=='__main__':generate(sys.argv[1])
