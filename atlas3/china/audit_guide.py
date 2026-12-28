from decide import *
import math,collections
def distances(a,b):
 return round(math.hypot((a['lat']-b['lat'])*111132,(a['lon']-b['lon'])*111132*math.cos(math.radians(a['lat']))))
def check(c):
 d={x['key']:x for x in pool(c)}
 issues=[]
 picks=keys(c,'picks');reject=keys(c,'reject')
 keep=lines(c,'picks')
 if picks&reject:issues.append(('double',picks&reject))
 if len(keep)!=len(picks):issues.append('repeated')
 for row in keep:
  k,g,t,en,zh,tag,note,tip,link=row
  if k not in d:issues.append(('picked missing',k));continue
  x=d[k]
  if x['g']!=g or x['state']!='Review':issues.append(('gate',k,x['g'],x['state']))
  if not x['lat'] or not x['lon']:issues.append(('missing pin',k))
  if not re.search('[一-龥]',zh):issues.append(('native',k,zh))
  if note[-1]!='.' or tip[-1]!='.':issues.append(('sentence',k))
  if re.search('[;:]',en+note+tip+tag):issues.append(('prose',k))
  if not link=='-' and not link.startswith('https://'):issues.append(('link',link))
 seen=set()
 for k in reject:
  if k not in d:issues.append(('reject missing',k))
 for keysraw,msg in lines(c,'reject'):
  for k in keysraw.split():
   if k in seen:issues.append(('reject repeated',k))
   seen.add(k)
 for i,ks,note in lines(c,'challenge'):
  for k in ks.split():
   if k!='-' and k not in d:issues.append(('challenge missing',i,k))
 for g,n,u,date,notes,ks in lines(c,'discovery'):
  for k in ks.split():
   if k!='-' and k not in d:issues.append(('discovery missing',n,k))
  if not re.match('https?://',u):issues.append(('nonurl',u))
 near=[]
 rows=[d[k] for k in picks if k in d]
 for j,x in enumerate(rows):
  for y in rows[:j]:
   if (dist:=distances(x,y))<140:near.append((dist,x['key'],y['key']))
 print(c,'Picks',len(keep),collections.Counter(r[1] for r in keep),'rejected',len(reject),'not assessed',len(names(c)),'issues',len(issues),issues[:12])
 if near:print('pairs within 140m',sorted(near)[:18])
 if names(c):print('unscreened',[x['key'] for x in names(c)[:10]])
if __name__=='__main__':
 for c in sys.argv[1:]:check(c)
