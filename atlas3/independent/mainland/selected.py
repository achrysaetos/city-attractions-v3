from audit import *
def stage(c):
 data,o,dis,s=get(c)
 cand={r['key']:r for r in data}
 idx={r['key']:i for i,r in enumerate(data)}
 tea=root/'blind'/c/'team'
 frozen={r[0]:r for r in tsv(tea/f'{c}.picks.tsv')}
 rej={k:r[1]for r in tsv(tea/f'{c}.reject.tsv')for k in r[0].split()}
 extra={p.stem.split('.')[1]:tsv(p)for p in (root/'staging').glob(f'{c}.*.tsv')}
 live=frozen.copy()
 for r in extra.get('picks',[]):live[r[0]]=r
 for r in extra.get('drop',[]):live.pop(r[0],None)
 for r in extra.get('address',[]):
  if r[0] in cand:cand[r[0]]['addr']=r[1]
 for r in extra.get('pins',[]):
  if r[0] in cand:cand[r[0]].update(lat=float(r[1]),lon=float(r[2]))
 return data,cand,idx,dis,frozen,rej,extra,live
def display(c,g='ASFER',summary=False):
 data,cand,idx,dis,fro,rej,ext,rows=stage(c)
 for k,p in rows.items():
  if p[1] not in g:continue
  r=cand.get(k,{})
  marker=('+' if k not in fro else ('*' if p!=fro[k]else ''))
  print(str(idx.get(k,k))+marker,p[1]+p[2],p[4],p[3],r.get('addr','')[:24], ('[NO]' if p[1] not in r.get('allowed','') else''),('' if summary else p[6]+' '+p[7]))
if __name__=='__main__':display(*sys.argv[1:])
