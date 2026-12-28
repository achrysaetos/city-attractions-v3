from query import *
from log_discovery import *
def lines(c,suffix):
 p=Path(c+'.'+suffix+'.tsv')
 return [s.split('\t') for s in p.read_text().splitlines() if s] if p.exists() else []
def keys(c,suffix):
 return {k for row in lines(c,suffix) for k in row[0].split()}
def names(c,g='ASRFE',state='Review',partial=True):
 d=pool(c)
 picked=keys(c,'picks'); reject=keys(c,'reject')
 return sorted([x for x in d if x['g'] in g and x['state']==state and (not partial or x['key'] not in picked|reject)],key=lambda x: (g.index(x['g']),-x['v']))
def summary(c,g='ASRFE',start=0,n=1000,mode='s',st='Review',partial=True):
 xs=names(c,g,st,partial)[start:start+n]
 for i,z in enumerate(xs,start+1):
  k=z['key'];labels=[]
  if z['native']:labels.append(z['native'])
  else:labels.append(z['name'])
  if mode=='l' and z['name']!=labels[0]:labels.append(z['name'][:47])
  if mode=='f':labels+=[' '.join(a for a in z['obs'][0].get('foods',[])[:3])]
  if mode in ['d','l','f']:labels+=[z['addr'][:36]]
  if mode in ['p','l']:labels+=[str(z['lat']),str(z['lon'])]
  if mode=='t':labels+=[str(z['tags'][:4])]
  row=[str(i),k,z['g'],f"{z['r']}·{z['v']}",z['area'],' '.join(labels)]
  print(' '.join(row))
def writedecisions(c,raw):
 picks=lines(c,'picks'); rejects=lines(c,'reject')
 used=keys(c,'picks')|keys(c,'reject')
 allkeys={o['key']:o for o in pool(c)}
 refs={v[-12:-4]:v.replace('http://','https://') for v,n in metadata(c) if '/content/' in v}
 for line in raw.splitlines():
  if not line.strip() or line.startswith('#'):continue
  row=line.strip().split('|')
  if len(row)==2:
   kk,msg=row;assert not any(a in msg for a in ';:\t')
   for k in kk.split():
    if k not in allkeys:raise TypeError(('key',k))
    if k in used:raise TypeError(('duplicate',k))
    used.add(k)
   rejects.append(row)
  else:
   assert len(row)==9,(len(row),row)
   key,g,grade,en,zh,tag,note,tip,url=row
   assert key not in used,key
   assert all(x.strip() for x in row)
   assert allkeys[key]['state']=='Review',(key,allkeys[key]['state'],allkeys[key]['reason'])
   assert allkeys[key]['g']==g,(key,allkeys[key]['g'],g)
   assert grade in ('22','21','12')
   assert not any(ch in note+tip+tag for ch in ':;\t'),note
   if url.startswith('@'):row[8]=refs[url[1:]]
   assert row[8]=='-' or row[8].startswith('https://')
   picks.append(row);used.add(key)
 for suffix,rows in [('picks',picks),('reject',rejects)]:
  if rows:Path(c+'.'+suffix+'.tsv').write_text(''.join('\t'.join(row)+'\n' for row in rows))
 print(c,len(picks),'picked',len(used)-len(picks),'rejected')
if __name__=='__main__':
 a=sys.argv
 if a[1]=='write':writedecisions(a[2],sys.stdin.read())
 else:summary(a[1],a[2],int(a[3]) if len(a)>3 else 0,int(a[4]) if len(a)>4 else 1000,a[5] if len(a)>5 else 's')
