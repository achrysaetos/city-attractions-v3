from food import *
from sgpick import *
def read():
 p,r=coverage('sg')
 return {d['key']:d for d in load('sg') if d['g']=='F'and d['state']=='Review' and d['key']not in p|r}
def draw(word='.',x='',maxn=120):
 data=read();docs=getdocs();patt=word;neg=x
 def info(i):
  s,t=i;n=qnames(t);label=t['tags'][:2]
  url=docs.get(s,'')
  f=('-'if not url else '+'if fetch(url)[0].get('code')==200 else '?')
  d=t['area'][:3];summ=t['name'].strip().split(' | ')[0].split(' - ')[0]
  return s+' '+f+summ[:maxn]
 def chosen(q):
  n=' '.join([q['key']]+q['tags']+q['alt'])
  return re.search(patt,n,re.I)and(not neg or not re.search(neg,n,re.I))
 seq=sorted([(k,d) for k,d in data.items() if chosen(d)],key=lambda r:r[1]['name'].lower())
 if os.getenv('RATE'):seq=sorted(seq,key=lambda p:-p[1]['v'])
 n=0
 for i in seq[int(os.getenv('START','0')):int(os.getenv('END','1000'))]:
  d=i[1]
  print(info(i),*((d['r'],d['v'],d['area'][:5],d['addr'][:30])if os.getenv('D')else []));n+=1
 print(len(seq),'results',n,'shown')
if __name__=='__main__':draw(*(sys.argv[1:]+['']*(3-len(sys.argv)))[:2],int(os.getenv('M','28')))
