import sys,json,pathlib
z=sys.argv[1]
f=pathlib.Path(z+'.selections.json')
if not f.exists():
 from rv import *
 f.write_text(json.dumps([list(x) for x in p.values()],ensure_ascii=False))
snap=json.loads(f.read_text())
idx={n[0]:i for i,n in enumerate(snap)}
assert len(idx)==len(snap)>10
ch=pathlib.Path(z+'.checks')
if not ch.exists():
 print(z,len(snap))
else:
 data={}
 for line in ch.read_text().splitlines():
  if not line or line[0]=='#':continue
  k,s,why=line.split(' ',2)
  k=int(k)
  assert k not in data and s in 'KDRI',k
  assert not any(u in why for u in ':;\t'),line
  data[k]=[{'K':'Keep','R':'Revise','D':'Drop','I':'Investigate'}[s],why]
 out=[]
 for i,r in enumerate(snap):
  if i in data:out.append('\t'.join([r[0],r[3]]+data[i]))
 print(len(out),'of',len(snap),'missing',sorted(set(range(len(snap)))-set(data))[:5])
 pathlib.Path(z+'.checked.tsv').write_text('\n'.join(out)+'\n')
