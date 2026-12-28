from selected import *
from sweep import dist
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np
def norm(a):
 return re.sub(r'(?:shanghai|shenzhen|beijing|上海市?|北京市?|深圳市?|china|人民[共]和国|restaurant|(?:official|original|main)?branch|(?:coffee)?shop|store|\(旗舰店\))','',rule.norm(a))
def pairs(c):
 d,k,id,dis,f,r,e,l=stage(c)
 extra=[]
 for x,o,reason in get(c)[1]:
  if x in k:continue
  extra.append(dict(key=x,name=o['name'],native=o.get('native'),addr=o.get('addr'),r=o['r'],v=o['v'],lat=o.get('lat'),lon=o.get('lon'),obs=[o],alt=[o['name'],o.get('native')]))
 d=d+extra
 aliases=[]; adds=[]; au=[];nn=[];nm=[]
 for i,v in enumerate(d):
  z=v['key'];names=list(v['alt'])+([l[z][3],l[z][4]] if z in l else[])
  names=list(dict.fromkeys(n for e in names if e for n in [norm(e),norm(e.split('(')[0].split('（')[0])] if len(n)>1))
  addresses=list(dict.fromkeys(norm(a.get('addr')) for a in v['obs'] if len(norm(a.get('addr')))>3))
  if not names:names=['']
  aliases.extend(names);adds.extend([' '.join(addresses)]*len(names));au.extend([i]*len(names))
 au=np.array(au)
 a=TfidfVectorizer(analyzer='char',ngram_range=(2,5),sublinear_tf=True).fit_transform(aliases)
 b=TfidfVectorizer(analyzer='char',ngram_range=(2,4),sublinear_tf=True).fit_transform(adds)
 selected={id[z]for z in l if z in id}
 wanted=sorted(selected|{i for i,v in enumerate(d)if v.get('state')=='Review' and v.get('g')!='F'})
 aliaspos=defaultdict(list)
 for j,i in enumerate(au):aliaspos[i].append(j)
 results=[]
 for i in wanted:
  v=d[i];s=v['key'];cat=l[s][1]if s in l else v['g']; seg=aliaspos[i]
  namecos=(a[seg]@a.T).toarray().max(axis=0)
  addcos=(b[seg[0]]@b.T).toarray()[0]
  scores=namecos+addcos*.35
  done=set()
  for j in np.argsort(-scores):
   if scores[j]<.22:break
   i2=au[j]
   if i==i2 or i2 in done or (i2 in selected and (i2<i or i not in selected)):continue
   done.add(i2);w=d[i2];t=w['key']
   metres=dist(w,v)if v.get('lon') and w.get('lon')else -1
   accepted= namecos[j]>=.69 or scores[j]>=.78 or (namecos[j]>.3 and addcos[j]>.6) or (namecos[j]>.27 and 0<=metres<500) or (0<=metres<100 and scores[j]>.22)
   if not accepted: continue
   platforms={o['platform']for o in v['obs']}
   extra=[o for o in w['obs']if o['platform'] not in platforms]
   q=rule.evaluate(c,cat,v['obs']+extra);passes=bool(q['band'])
   if s not in l and not (extra and bool(v['band'])!=passes):continue
   results.append([c, str(i)+('+'if s in l else''), str(i2)+('+'if t in l else''), int(metres),round(namecos[j]*100),round(addcos[j]*100),v['native']or v['name'],w['native']or w['name'],w['addr'] or '-',[o['platform']for o in extra], 'change'if bool(rule.evaluate(c,cat,v['obs'])['band'])!=passes else ''])
 output(home/f'{c}.pairs.tsv',results)
 return len(results)
if __name__=='__main__':
 for c in 'sh sz bj'.split():print(c,pairs(c))
