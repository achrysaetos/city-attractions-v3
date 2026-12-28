from eventcheck import *
from dossiers import *
def glance():
 p=rows('ty.picks.tsv')
 found={e for x in rows('ty.discovery.tsv') for e in x[5].split()}
 indices={u:str(f)[:-5]+'.'+str(i) for f in LISTS for i,u in linksheet(f.stem).items()}
 k=codes('ty');nk={v:i for i,v in k.items()}
 for x in p:
  if x[0] in found or x[-1]=='-':continue
  u=x[-1];print(nk.get(x[0],x[0]),x[3],indices.get(u,u),cached(u)[0]['title'][:53])
if __name__=='__main__':glance()
