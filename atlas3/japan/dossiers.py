from review import *
def load(c):
 q=candidates(c); K=codes(c)
 return {i:q[k] for i,k in K.items() if k in q}
def info(c,ids,mode='t'):
 q=load(c)
 for k in ids.split():
  r=q.get(k)
  if not r:print(k,'missing');continue
  o=[k]
  if 'k'in mode:o.append(r['key'])
  o.append(r['name'][:36]);tags=r['tags']
  if 'n'in mode:o.append(r['native'])
  if 'a'in mode:o.append(r['addr'][:98])
  if 't'in mode:o.append(', '.join(tags)[:48])
  if 'p'in mode:o.append(r['area'])
  if 'u'in mode:o.append(r['web'].split('?')[0][:85])
  if 'o'in mode:o.append(' '.join(f"{a['platform']}{a['r']}/{a['v']}"for a in r['obs']))
  if 's'in mode:o.append(' '.join(f"{a['key']}"for a in r['obs']))
  if 'g'in mode:o.append(f"{r['lat']} {r['lon']}")
  print(' '.join(map(str,o)))
def remaining(c,g='F'):
 q=load(c);stat=statuses(c);return {i:r for i,r in q.items() if r['state']=='Review' and r['g']==g and r['key'] not in stat}
def scan(c,g='F',mode='t',expr='.',minimum=0):
 q=remaining(c,g)
 keys=' '.join(i for i,r in q.items()if r['v']>=minimum and re.search(expr,r['name']+' '+','.join(r['tags']),re.I))
 info(c,keys,mode)
def outlets(c,nums):
 q=load(c)
 for n in nums.split():
  u=q[n]['web'].split('?')[0]
  if not u or any(h in u for h in ['instagram','tabelog.com','twitter.com','facebook','youtu','line.me','www.google','x.com','hotpepper.jp','maps.']):continue
  print(u.replace('http://','https://'))
if __name__=='__main__':info(*sys.argv[1:])
def hunt(c,pat,mode='pn',states=False):
 q=load(c);ids=[]
 for i,r in q.items():
  if re.search(pat,' '.join(r['alt']),re.I):ids.append(i)
 info(c,' '.join(ids),mode)
 if states:
  for _,r,state in candidates(c,'outpool'):
   if re.search(pat,r['name'],re.I):print('OUT',r['key'],r['name'][:42],state)
