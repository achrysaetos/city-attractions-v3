from assist import *
from urllib.parse import urlsplit
def newbatch(c,start,stop):
 d=all_rows(c)
 keys=Path('logs/'+c+'.possible').read_text().splitlines()
 rr=candidates(c,d);rks={a['key']:i for i,a in enumerate(rr,1)}
 roots={k:x['key']for x in rr for k in x['evidence']}
 for j,s in enumerate(keys,1):
  if j<start or j>stop:continue
  k=s.split()[2]
  if k not in d:continue
  x=d[k];adr=x.get('addr')or''
  adr=re.sub('Japan, 〒[0-9-]+ Tokyo, (.+? City, |Shibuya, |.*? Ward, )?', '', adr)
  adr=re.sub(', (?:[A-Za-zō -]+ City|Shibuya|Tokyo)[, ].+$','',adr)
  site=urlsplit(x.get('website')or'').hostname or''
  p=roots.get(k,k);print(j,k,rks.get(p,'-'),x['name'][:24],adr[:60],site[:22])
  near=[]
  for z in d.values():
   l=z['key']
   if l==k or z.get('closed')or z['v']<36 or not z.get('lat'):continue
   if abs(z['lat']-x['lat'])>.0018 or abs(z['lon']-x['lon'])>.00193:continue
   di,sm=cmp(x,z)
   if sm>83 or di<24 or (di<98 and sm>43):
    if roots.get(l)==p:continue
    key=roots.get(l,l)
    near.append((di,str(int(round(di)))+'m '+l+' '+z['name'][:23]+' '+str(z['r'])+'/'+str(z['v'])))
  if near:print(' ', ' | '.join(val for _,val in sorted(near)[:4]))
if __name__=='__main__':newbatch(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))

