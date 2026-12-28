"""Apply an explicit second review, then compare with the first record and the older published edition.
The comparison below cannot grant a place a by-pass. Serving decisions come only from the review ledger.
"""
from collect import *
import itertools,copy
def soft(t):return ''if t in (None,'-')else str(t)
def yn(b):return 'Yes'if b else'No'
def rank_label(x):return x['name']if x else ''
def pin_distance(a,b):
 return round(distance((a['lat'],a['lon']),(b['lat'],b['lon'])))if a.get('lat')and b.get('lat')else None
def failure(c,g,obs):
 if not obs or g not in CODES:return ''
 v=evaluate(c,g,obs);n,r,q=v['n'],v['r'],v['q']
 if v['veto']:
  lows=[f"{a['source']} {a['r']:.1f} from {a['v']:,}"for a in obs if a['key']in v['veto']]
  return 'A low rating blocks every path. '+', '.join(lows)+'.'
 if v['band']:return ''
 def missing(band,req):
  need=max(req[0],math.ceil(P['scales'][c]*req[1]-1e-9))
  diff=[]
  if n<need:diff.append((min(4,math.log2(need/n)),f'at least {need:,} reviews'))
  if r+1e-9<req[2]:diff.append(((req[2]-r)*4,f'{req[2]:.1f} lead stars'))
  if q+1e-9<req[3]:diff.append(((req[3]-q)*4,f'a combined rating of {req[3]:.2f}'))
  if band=='Agreement'and v['agreement']<2:diff.append((2-v['agreement'],f"two platforms at {P['agreement'][g]:.1f} with at least 100 reviews each"))
  return sum(d for d,_ in diff)+.45*len(diff),' and '.join(s for d,s in diff)
 b,s=min([(b,missing(b,req))for b,req in P['bands'][g].items()],key=lambda m:m[1][0])
 return f"All four paths fall short. The {b} path still needs {s[1]}."
def ids(x):return set([x['key']]+[q['key']for q in x.get('obs',x.get('sources',[]))])
def tests(c,x):
 g=x['g'];obs=x['obs']
 if not obs or g not in CODES:return {}
 def ev(o):return bool(evaluate(c,g,o)['band'])
 if x['state']=='Review':
  stab=stability(c,g,obs)
  return dict(stab)
 if x['state']!='Below':return {}
 more=any(ev([dict(i,r=min(5,i['r']+.1))if i==a else i for i in obs])for a in obs)
 higher=ev([dict(i,v=math.ceil(i['v']*1.25))for i in obs])
 change=[a['key']for a in obs if len(obs)>1 and ev([i for i in obs if i!=a])]
 strongest=[a['key']for a in obs if ev([a])]
 return dict(more=more,higher=higher,change=change,alone=strongest)
def standard_reason(c,record):
 g=record['g'];state=record['state']
 if state=='Scope':return 'The listing has no clear visit within the five categories.'
 if state=='Unlocated':return 'A reliable public visit point in this city could not be established.'
 if state=='Below':return failure(c,g,record['obs'])
 return {'F':'We found too little to distinguish the food or drink at this exact branch from accessible alternatives.',
  'R':'The evidence for this address does not establish a distinctive selection, design or craft worth a separate trip.',
  'A':'The evidence does not establish a focused, distinctive public walk with several things to notice.',
  'S':'The available evidence did not establish a strong enough reason to see this particular site in person.',
  'E':'The available evidence did not establish a specific, repeatable activity at this location worth a dedicated visit.'}[g]
def similarity(a,b):
 return max((cmp(x,z)for x in [a['name'],a.get('native')] for z in b['alt']),default=0)
def linkrefs(c,folder):
 dest=root/folder
 if not dest.exists():return []
 return tsv(dest/f'{c}.tsv')
class Casebook:
 def __init__(self,c,strict=False,make=False):
  self.c=c;self.strict=strict;self.bad=[];self.questions=[];self.control=[]
  self.flags=[];self.follow=[];self.edited=[];self.usercollected={};self.delta=[]
  self.start=root/'blind'/c
  self.path=field(c,'picks.tsv')
  verify(c)
  if make:export(c,'all','candidate')
  self.arr,self.ex,self.idx=load(c,'candidate')
  self.raw={q['key']:q for x in self.arr for q in x['obs']}
  self.exid=defaultdict(list)
  for k,a,why in self.ex:
   self.raw[a['key']]=a
   self.exid[k].append((a,why))
   if k!=a['key']:self.exid[a['key']].append((a,why))
  self.active={x['key']:x for x in self.arr}
  self.frozen,self.firstex,self.firstid=load(c,'blind/'+c+'/review')
  self.initial={r[0]:r for r in tsv(self.start/'team'/f'{c}.picks.tsv')}
  self.stage={r[0]:r for r in tsv(self.path)}
  assert len(self.initial)==len(tsv(self.start/'team'/f'{c}.picks.tsv'))
  assert len(self.stage)==len(tsv(self.path))
  self.reasons={};self.actions={}
  self.changes={r[0]:r[1]for r in tsv(field(c,'why.tsv'))}
  self.drop={k:r for ks,r in tsv(field(c,'drop.tsv'))for k in ks.split()}
  self.priorChecks=[]
  for suffix in ['reject.tsv','drop.tsv']:
   for keys,text in manual(c,suffix):
    for k in keys.split():
     if k not in self.idx and k not in self.exid:self.questions.append(['unmatched rejection',k,text])
     canonical=self.key(k)
     self.reasons[canonical]=text
  self.keep={}
  for k,first in self.initial.items():
   if k in self.drop:
    self.edited.append([k,first[3],'Removed',self.drop[k]])
    continue
   official=self.key(k)
   if official in self.stage:continue
   if official!=k:
    self.bad.append(['supply corrected key for pick or record removal',k,official,first[3]])
    continue
   self.keep[k]=first
  for k,row in self.stage.items():
   assert k in self.active and len(row)==9,(c,row)
   self.keep[k]=row
   before=next((r for x,r in self.initial.items() if self.key(x)==k),None)
   action='Added'if before is None else 'Changed category'if before[1]!=row[1]else 'Changed priority'if before[2]!=row[2]else 'Edited'
   if not self.changes.get(k):self.bad.append(['Missing rationale for change',k,action])
   self.edited.append([k,row[3],action,self.changes.get(k,'')])
  self.included={}
  for k,row in self.keep.items():
   if k not in self.active:self.bad.append(['missing live pick',k,row[3]]);continue
   x=self.active[k]
   if k in self.reasons and k not in self.stage:self.questions.append(['Both selected and previously rejected',k,self.reasons[k]])
   if x['state']!='Review' or x['g']!=row[1]:
    self.bad.append(['not eligible',k,row[3],x['state'],x['g'],row[1],x['reason']]);continue
   try:self.included[k]=rankone(c,x,row)
   except Exception as e:self.bad.append(['error rendering pick',k,str(e)]);continue
   self.flags.extend([k,flag,row[3]]for flag in concerns(c,x))
   if re.search(r'[:;：；]|—',row[6]+row[7]):self.questions.append(['editorial punctuation',k,row[3]])
  self.published=rankall(list(self.included.values()))
  self.checks={k:tests(c,x) for k,x in self.active.items()if x['v']>=80}
  self.need=[]
  for k,x in self.active.items():
   if k in self.included:continue
   if x['state']=='Review' and k not in self.reasons:
    self.need.append([k,x['g'],x['name'],x['native'],x['r'],x['v'],x['area'],x['url']])
  self.compare_control()
  self.compare_challenges()
  self.compare_prior()
  self.history()
  self.build_pairs()
  if strict:
   assert 0<len(self.keep)<=P['cap']and len(self.included)==len(self.keep)
   assert not self.bad,(c,'issues',self.bad[:3])
   assert not self.need,(c,'open decisions',self.need[:4])
   assert all(r['scope']!='missing'for r in self.previous),(c,'prior matches')
 def key(self,k):return self.idx.get(k,{}).get('key',k)
 def hold(self,k):
  if k in self.idx:return self.idx[k]['state']
  if k in self.exid:return self.exid[k][0][1]
  return 'No match'
 def outcome(self,k):
  if k in self.idx:
   x=self.idx[k];k=x['key']
   if k in self.included:return 'Selected'
   if x['state']=='Review':return 'Visitor test' if k in self.reasons else 'Pending'
   return x['state']
  return self.hold(k)
 def reason(self,k):
  short=self.key(k)
  if short in self.included:return self.included[short]['why']
  if short in self.reasons:return self.reasons[short]
  if short in self.active:return standard_reason(self.c,self.active[short])
  typ=self.outcome(k)
  return {'Closure flag':'A closure signal needs a stronger reopening check.','Outside':'The visit point is outside the city boundary.','Duplicate':'A second record covers the same listing.'}.get(typ,'No reliable match to a current review listing.')
 def compare_control(self):
  c=self.c
  updates={r[0]:r for r in tsv(field(c,'control.tsv'))}
  seen=set()
  for key,f in zip('GWMRE',['guide-map','neighborhood-map','bib-map','retail-map','programs-map']):
   source=root/f'checks/{c}.{key}.check.json'
   if not source.exists():continue
   records=read(source)
   doc={o['code']:o for o in records}
   matches=[r for r in tsv(root/f'calibration/{f}.tsv')if r[0].startswith(c)]
   if key in 'RE' and not matches:continue
   assert len(matches)==len(doc) and len(set(r[0]for r in matches))==len(doc),(c,f,len(matches),len(doc))
   for row in matches:
    code,mode,ks,note=updates.get(row[0],row)
    rec=doc[code]
    seen.add(code)
    candidates=list(dict.fromkeys(self.key(k)for k in soft(ks).split()))
    missing=[k for k in candidates if k not in self.idx and k not in self.exid]
    if missing:self.bad.append(['control unmatched',code,ks,' '.join(missing)])
    actual=[k for k in candidates if k in self.included]
    definitive=mode=='direct'
    k=(actual or candidates or [''])[0]
    status=self.outcome(k) if definitive else {'gap':'Evidence gap','scope':'Out of scope','broad':'Broad region','related':'Related only','outside':'Outside'}.get(mode,mode)
    obj=dict(code=code,kind=key,source=rec['source'],title=rec['name'],mode=mode,ids=candidates,ranked=actual,note=soft(note),detail=self.reason(k) if k and definitive else '',decision=status,list=rec.get('listpage')or rec.get('url'),url=rec['url'],date=rec['date'],sampling=rec.get('sampling',''),original=rec.get('listing',''),position=rec.get('position'))
    self.control.append(obj)
  assert not (set(updates)-seen)
 def compare_challenges(self):
  c=self.c;base=tsv(self.start/'team'/f'{c}.seeds.tsv')
  new={row[0]:row for row in tsv(field(c,'challenge.tsv'))}
  inquiry={row[0]:row for row in tsv(self.start/'team'/f'{c}.challenge.tsv')}
  inquiry.update(new)
  self.leads=[]
  for n,(g,title,alt,*etc)in enumerate(base,1):
   assert g in CODES
   if str(n) not in inquiry:self.bad.append(['missing seed',n,g,title]);continue
   i,keys,note=inquiry[str(n)];keys=soft(keys).split()
   matches=list(dict.fromkeys(self.key(k)for k in keys))
   unknown=[k for k in matches if k not in self.idx and k not in self.exid]
   if unknown:self.bad.append(['seed keys unknown',n,*unknown])
   hits=[k for k in matches if k in self.included]
   self.leads.append(dict(code=c+'L'+i.zfill(3),g=g,name=title,native=soft(alt),match=matches,note=soft(note),selected=hits,reason=[self.outcome(k)for k in matches]))
  assert len(self.leads)==len(base),(c,len(self.leads),len(base))
 def compare_prior(self):
  # No previous shortlists are used until after a verifiable current first-pass record.
  c=self.c
  prev=read(root.parent/f'atlas2/release/{c}_final.json')
  links={r[0]:r[1:]for r in tsv(field(c,'prior.tsv'))}
  self.previous=[];self.repeated=defaultdict(list)
  for old in prev:
   key=old['key'];n=self.key(key)
   refs=ids(old);corpus={self.key(k)for k in refs if k in self.idx}
   desc=''
   if key in links:
    k,desc=links[key];k=soft(k)
    assert k==self.key(k) and (not k or k in self.idx or k in self.exid)
    status='manually checked'
   elif n in self.idx:
    k=n;status='same ID'
   elif len(corpus)==1:k=next(iter(corpus));status='source ID'
   elif key in self.exid:k=key;status='inactive'
   else:k='';status='missing'
   obj=self.idx.get(k,{})
   alt=','.join(sorted(corpus-{k}))
   shift=pin_distance(old,obj)
   hit=self.included.get(k)
   if status!='manually checked'and (not k or not obj or alt or (shift or 0)>350 or similarity(old,obj)<50):
    self.priorChecks.append([key,old['name'],n,alt,k,obj.get('name'),obj.get('native'),shift,status])
   decision=self.outcome(k)
   self.previous.append(dict(old=key,rank=old['rank'],name=old['name'],native=old.get('native',''),category=old['category'],url=old['url'],key=k,scope=status,other=alt,shift=shift,selected=hit is not None,now=hit['rank']if hit else None,decision=decision,note=desc,reason=self.reason(k)))
   if k:self.repeated[k].append(key)
 def history(self):
  # Trace the impact on the frozen and the final assembly of the raw observations.
  self.historyRows=[]
  for x in self.arr:
   k=x['key'];ref=self.firstid.get(k)or next((self.firstid[o['key']]for o in x['obs']if o['key']in self.firstid),{})
   before=ref.get('state','Absent');after=x['state']
   variant=''.join(x['routes'])
   if ref and before==after and ref['g']==x['g']and ref['key']==k and [(i['key'],i['r'],i['v'])for i in x['obs']]==[(i['key'],i['r'],i['v'])for i in ref['obs']]and ref['lat']==x['lat']and ref['lon']==x['lon']and k not in self.changes and k not in self.drop:continue
   info=self.changes.get(k)or self.drop.get(k)
   if not info:info=('Newly gathered review record.'if not ref else 'Place type checked against the visit.'if ref.get('g')!=x['g']else 'Location or set of matching records revised.')
   self.historyRows.append((k,x['name'],ref.get('key'),before,after,ref.get('g'),x['g'],','.join(o['key']for o in ref.get('obs',[])),','.join(o['key']for o in x['obs']),info))
  q={z['key']:z for z in read(root/f'screen/{self.c}.json')}
  for x in self.arr:
   k=x['key'];fresh=[o for o in x['obs']if o['batch']!='archive'];archive=[o for o in x['obs']if o['batch']=='archive']
   if not(fresh or x.get('g')!=(q.get(k)or{}).get('g')):continue
   base=evaluate(self.c,x['g'],archive)
   self.delta.append(dict(key=k,title=x['name'],new=[o['key']for o in fresh],old=[o['key']for o in archive],before=base['band'],after=x['band'],count=bool(archive),initial=q.get(k,{}).get('g'),g=x['g'],selected=k in self.included,state=x['state']))
 def build_pairs(self):
  self.close=[];self.overlap=[]
  p=self.published
  for a,b in itertools.combinations(p,2):
   gap=pin_distance(a,b)
   sim=max(cmp(a['name'],b['name']),cmp(a['native'],b['native']))
   if min(len(a['name']),len(b['name']))<4:sim=0
   if gap<125 or gap<=300 and a['group']==b['group'] or sim>=80 or ids(self.idx[a['key']]) & ids(self.idx[b['key']]):
    self.close.append([gap,sim,a['key'],b['key'],a['group'],b['group'],a['name'],b['name']])
  for a in p:
   candidates=[z for z in self.arr if z['key'] not in self.included and z['v']>=50 and z['g']!='X'and z['lat']and abs(a['lat']-z['lat'])<=.005 and abs(a['lon']-z['lon'])<=.006]
   for x in candidates:
    gap=pin_distance(a,x);sim=similarity(a,x)
    if gap<15 and a['group']==x['g'] or sim>75 and gap<400 or sim>48 and gap<65 and a['group']==x['g']:
     self.overlap.append([gap,sim,a['key'],x['key'],a['group'],x['g'],a['name'],x['name'],x['v'],x['r'],x['state']])
 def save(self):
  c=self.c;d=root/'qa'
  def emit(s,rows):savefile(d/f'{c}.{s}.tsv',rows)
  emit('issues',self.bad);emit('open',self.need);emit('questions',self.questions)
  emit('priorcheck',self.priorChecks)
  emit('legacy',[[r['old'],r['name'],r['key'],r['decision'],r['reason']]for r in self.previous])
  emit('control',[[x['code'],x['title'],x['mode'],' '.join(x['ids']),x['decision'],x['note'],x['detail']]for x in self.control])
  emit('pairs',sorted(self.close));emit('adjacent',sorted(self.overlap));emit('history',self.historyRows);emit('reasons',self.edited)
  emit('acquired',[[r['key'],r['title'],r['g'],r['before'],r['after'],r['state'],' '.join(r['new']),' '.join(r['old'])]for r in self.delta if r['new']and(bool(r['before'])!=bool(r['after'])or r['selected'])])
  emit('selections',[[p['rank'],p['cr'],p['group'],p['key'],p['name'],p['rating'],p['reviews'],round(p['avg'],2),round(p['score'],3),p['grade'],p['area'],','.join(o['key']for o in p['proof']),' '.join(concerns(c,self.idx[p['key']]))]for p in self.published])
  emit('check-pins',[[p['key'],p['name'],p['area'],p['addr'],p['pinnote'],(p['station']or[''])[0],(p['station']or['',''])[1],p['pinSource'],p['site']]for p in self.published])
  emit('flagged',self.flags)
  print(c,len(self.included),'current',len(self.need),'open',len(self.bad),'errors',len(self.questions),'watch',len(self.previous),'prior',sum(v['selected']for v in self.previous),'remain',len(self.control),'controls',len(self.leads),'leads',len(self.close),'pairs',len(self.overlap),'outside pairs',flush=True)
 def commit(self):
  c=self.c
  assert self.strict and not self.bad
  obj=ranked(c,self.arr,self.keep.values(),'final')
  assert len(obj['meta']['routes'])>=1
  assert sum(len(v)for v in self.repeated.values())<=len(self.previous)
  assert obj['rows']==self.published or all(a['uid']==b['uid']for a,b in zip(obj['rows'],self.published))
  write(root/f'final/{c}.json',obj)
  print('Verified',names[c],len(self.included),len(obj['meta']['routes']),'walks',flush=True)
def run(c,strict=False):
 a=Casebook(c,False,True);a.save()
 if strict:
  b=Casebook(c,True);b.commit()
if __name__=='__main__':
 (root/'candidate').mkdir(exist_ok=True)
 for c in sys.argv[1:]:
  if c in names:run(c,'--final'in sys.argv)

