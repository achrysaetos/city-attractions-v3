from v2 import *
from pathlib import Path
ranges={'sg':'7-18 20-36 38-55 56-65 70-71 73-75','hk':'3-10 12-13 15-18 20-21 23-35 37 39-56 58-71 73-74 76 78-82 84-85 87-88 90-91 93 97-100 104-107 109-110 112-113'}
for c in ('sg','hk'):
 g,ex,ch=decisions(c)
 vals={i for token in ranges[c].split() for start,end in [((int(token.split('-')[0])),int(token.split('-')[-1]))]for i in range(start,end+1)}
 groups=[]
 for l in Path('checks/'+c+'.unjoined.tsv').read_text().splitlines():
  q=l.split('|',1)[0].split()
  if int(q[0]) in vals:
   a,b=q[-2:]
   assert a.startswith(('w','d')) and b.startswith('t'),q
   groups.append([a,b])
 if c=='hk':groups.append(['w449305','t6725566'])
 current=visitor(c)
 s=set()
 for group in groups:
  for key in group:
   assert key not in current and key not in ex and g.get(key,key)==key and key not in s,(key,c,group)
   s.add(key)
 print(c,len(groups))
 if 'go'in sys.argv:
  with open('edits/'+c+'.merge','a')as file:
   file.write('\n'+'\n'.join(' '.join(q)for q in groups)+'\n')

