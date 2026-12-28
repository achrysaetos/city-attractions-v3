from audit import *
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
def match(c):
 data,out,dis,seeds=get(c)
 allnames=defaultdict(set)
 for i,row in enumerate(data):
  for x in [row['name'],row['native'],*row['alt']]:
   if x: allnames[rule.norm(x)].add(i)
 idx={v['key']:i for i,v in enumerate(data)}
 for row in dis:
  for k in row[-1].split():
   if k in idx: allnames[rule.norm(row[1])].add(idx[k])
 for k,v,t in out:
  if k in idx: allnames[rule.norm(v['name'])].add(idx[k])
 def clean(x):
  return re.sub('^(?:shanghai|beijing|shenzhen|上海市?|北京市?|深圳市?)','',rule.norm(x)) or rule.norm(x)
 v=TfidfVectorizer(analyzer='char',ngram_range=(2,5),sublinear_tf=True)
 A=v.fit_transform([clean(x) for x in allnames])
 B=v.transform([clean(x) for s in seeds for x in s[1:3]])
 score=(B@A.T).toarray()
 lkeys=list(allnames)
 rows=[]
 for j,s in enumerate(seeds):
  scores=defaultdict(float)
  for l,w in enumerate(score[2*j:2*j+2].max(axis=0)):
   if w<0.04: continue
   n=clean(lkeys[l])
   for a in allnames[lkeys[l]]:
    d=data[a]
    good=w+(0.03 if d['g']==s[0] else 0)+(0.05 if d['v']>=100 else 0)
    if len(s[2])>2 and s[2] in lkeys[l]:good+=0.05
    scores[a]=max(scores[a],good)
  ranking=sorted(scores,key=lambda k:-scores[k])
  row=[str(j+1),s[2]]
  for a in ranking[:9]:
   d=data[a]
   row.append(str(a)+'='+str(round(scores[a]*100))+' '+(d['native'] or d['name'])[:31]+' '+str(d['r'])+'/'+str(d['v'])+('*' if s[0] in d['allowed'] and d['lat'] and d['off']==0 else ''))
  rows.append(row)
 output(home/f'{c}.matches0.tsv',rows)
def disp(c,start=1,end=1000,lim=3):
 rows=tsv(home/f'{c}.matches0.tsv')
 for r in rows[start-1:end]:
  print(' | '.join(r[:lim+2]))
if __name__=='__main__':
 if len(sys.argv)==1:
  for c in 'sh sz bj'.split():match(c)
 else:disp(sys.argv[1],*(int(x)for x in sys.argv[2:]))
