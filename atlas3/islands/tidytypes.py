from places import *
def clean_types(c):
 d={}
 for keys,g in rows(c+'.types.tsv'):
  assert len(g)==1 and g in 'ASFRXE',g
  for k in keys.split():
   assert re.fullmatch('[a-z][0-9]+',k),k
   d[k]=g
 rr=[]
 for l in 'ASFREX':
  ks=sorted(k for k,g in d.items()if g==l)
  for i in range(0,len(ks),10):rr.append([' '.join(ks[i:i+10]),l])
 savetab(c+'.types.tsv',rr)
for c in sys.argv[1:]:clean_types(c)
