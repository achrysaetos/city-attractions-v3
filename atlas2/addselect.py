from assist import append
from finish import *
def use(c,lines,pairs=''):
 g=get_guide(c)
 if pairs:append(c,'merge',pairs.splitlines())
 keys=[]
 for l in lines.splitlines():
  if not l:continue
  k=l.split('|')[0]
  if k in g:
   assert '|' not in l or l.split('|')[2]==g[k][1],k
  else:
   assert l.count('|') in (3,4)
   append(c,'guide',[l])
  keys.append(k)
 append(c,'extra',keys)
 print('added',c,len(keys))

