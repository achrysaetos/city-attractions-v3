"""Directed checks for both types of mistakes. Flags for review, never automatic evidence."""
from model import *
from rapidfuzz import fuzz,process
import itertools
def aliasindex(arr,ex):
 # Associate all source keys and aliases including duplicate same-platform; preserve suppressed reasons.
 out={z['key']:z for z in arr}
 for z in arr:
  for a in z['obs']:out[a['key']]=z
 for k,v,why in ex:
  if k in out and why=='Duplicate':out[v['key']]=out[k]
 return out
def load(c,sub='checks/preview'):
 a=read(root/sub/f'{c}.json')
 er=read(root/sub/f'{c}.out.json')
 return a,er,aliasindex(a,er)
def extract(x,letters):
 return [o for o in x['obs'] if o['key'][0]in letters]
def fulltags(o):
 return ' '.join(o.get('cat')or[])
def cmp(a,b):
 if not a or not b:return 0
 a=norm(a);b=norm(b)
 if len(a)>4 and len(b)>4 and (a in b or b in a):return 95
 return round(fuzz.ratio(a,b))
def keyname(q):
 return q['key']+' '+clean(q['name'])[:60]+' '+(q.get('area')or'-')
def vcmp(o):
 return o['key']+' '+clean(o['name'])[:55]+' '+str(o['r'])+'/'+str(o['v'])+' '+fulltags(o)[:34]
def hotel(o):
 return bool(rx(r'\bhotel\b|\bresort[s]?\b|lodging|guest house|酒店|旅館|宾馆|大饭店').search(' '.join([o['name'],fulltags(o)])))
def bad(o):
 return bool(rx(r'(?:bus|metro|train|subway|ferry) station|travel agency|tour operator|car hire|airport terminal|car park|booking office|ticket office|ticketing|parking lot|cruise agent|apartment complex|convention hall|visa service|visitor cent|ticket seller|学校|大學|游船码头|客运站|有限公司').search(' '.join([o['name'],fulltags(o)])))
def span(oo):
 pts=[(i['lat'],i['lon'])for i in oo if i.get('lat')]
 return max([round(distance(a,b))for a,b in itertools.combinations(pts,2)]+[0])
def concerns(c,x):
 obs=x['obs'];z=[]
 if len(obs)>1:
  extent=span(obs);sim=max([cmp(a.get('name'),b.get('name'))for a,b in itertools.combinations(obs,2)]+[0])
  if extent>=dict(F=120,S=440,A=1200,R=250,E=200).get(x['g'],500):z.append('apart')
  if len({hotel(i) for i in obs})>1:z.append('hotel')
  if any(bad(i) for i in obs):z.append('scope')
  if len({types([i])for i in obs})>1 and any(types([i]) in 'XFR' for i in obs):z.append('type')
  alleng=all(re.search(r'[a-zA-Z]{3}',i['name'])and re.search(r'[\u3040-\u9fff]',i['name'])==None for i in obs)
  if sim<50 and alleng:z.append('alias')
  if max(i['r']for i in obs)-min(i['r']for i in obs)>.59 and len([i for i in obs if i['v']>=100])>=2:z.append('different')
  if len({i.get('platform')for i in obs})<len(obs):z.append('doubled')
  if any(i.get('closed')for i in obs):z.append('closed')
 if x['off'] and x['off']>0:z.append('border')
 if x['r']>=4.95 and x['v']>=500:z.append('perfect')
 if x['r']>=4.9 and x['v']>=1000 and len(obs)==1 and x['g']in 'EFS':z.append('unconfirmed')
 if x['band'] and not any(i.get('lat')for i in obs):z.append('no source point')
 return z
def savefile(p,vals):
 p.parent.mkdir(exist_ok=True,parents=True)
 p.write_text(''.join('\t'.join(clean(x if x!=0 else '0')or'-'for x in r)+'\n'for r in vals))
def risk(c,sub):
 a,er,index=load(c,sub)
 rows=[];subset=[];opp=[];hidden=[]
 for x in a:
  obs=x['obs']
  good=x['state']=='Review'
  candidates=[i for i in obs if evaluate(c,x['g'],[i])['band']]
  if not(candidates or x['band']):continue
  z=concerns(c,x)
  if z:rows.append([','.join(z),span(obs),x['key'],x['g'],x['state'],*map(vcmp,obs)])
  if x['state']=='Below' and candidates:subset.append([x['key'],x['g'],span(obs),','.join(z),*map(vcmp,obs)])
 for key,e,why in er:
  if why=='Closure flag'and e['v']>=100 and e['r']>=4 and (x:=index.get(key))and x['band']:
   hidden.append([why,key,e['key'],e['name'],e['r'],e['v'],x['name'],x['g']])
  if why=='Duplicate'and e['v']>=100 and (x:=index.get(key))and x['band']:
   other=next((t for t in x['obs']if e['platform']==t['platform']),None)
   if not other:continue
   if abs(other['r']-e['r'])>=.19 or span([e,other])>200:
    hidden.append([why,key,e['key'],e['name'],e['r'],e['v'],x['name'],x['g'],other['r'],other['v'],span([e,other])])
 for what,dat in [('risk',rows),('lost',subset),('hidden',hidden)]:
  savefile(root/'qa'/f'{c}.{what}.tsv',sorted(dat))
 print(c,'flags',len(rows),'lost',len(subset),'hidden',len(hidden),Counter(k for s,*_ in rows for k in s.split(',')),flush=True)
if __name__=='__main__':
 for c in sys.argv[2:]or names:risk(c,sys.argv[1]if sys.argv[1:]else 'checks/preview')

