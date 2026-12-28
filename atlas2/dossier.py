"""Evidence audit. The travel list is exactly release/<code>_final.json. Ledger = evaluated names only."""
from release2 import *
from collections import Counter,defaultdict
def usable(url):
 if not url:return ''
 try:q=urlsplit(url)
 except:return ''
 if q.scheme!='https' or q.username or q.password or not q.hostname:return ''
 return url
def display_reason(s):
 return s.replace(' rather than ',' instead of ').replace('; ','. ').replace('XHS','Xiaohongshu').strip()
def oldset(c,g):
 old=load('data/'+c+'_final.json')
 return {g.get(p['key'],p['key']):p for p in old if p['rank'] and (c!='tw'or any(a.covers(Point(p['lon'],p['lat']))for a in bounds(c).values()))}
def generate_dossier(c,partial=False):
 d=get_sources(c);trace={};rr=choose(c,d,trace)
 if partial:out,m,pool=approval(c,d,rr,True)
 else:
  out,m,pool=approval(c,d,rr,False)
  assert out==load(f'release/{c}_final.json'),(c,'rebuild release first')
  # Record the same observation cutoff as the source-pair dossier during collection.
  dump(BASE/f'{c}_meta.json',m)
  assert pool==load(f'release/{c}_pool.json'),(c,'rebuild weights first')
 g,ex,ch=decisions(c);why=visitor(c);drop=dropped(c);guide=get_guide(c)
 selected={x['key']:x for x in out};prev=oldset(c,g)
 entries={q['key']:q for q in rr};evidence={k:x['key']for x in rr for k in x['evidence']}
 problems=[];seen=set();polished=[]
 for x in rr:
  k=x['key'];v=selected.get(k,{})
  state=outcome(x,selected,why,drop)
  label=guide.get(k,[None,x['name']])[1]
  reason=display_reason(v['why']if v else '; '.join(x['reasons'])if not x['qualified']else drop.get(k,state))
  if not partial:assert state!='Pending review'
  for pp in x['pairs']:
   assert pp['key']not in seen,(c,k,pp['key'])
   assert usable(pp['url']),pp['url']
   seen.add(pp['key'])
  old=prev.get(k,{})
  def split(q):return dict(key=q['key'],r=q['rating'],n=q['reviews'],shown=q['shown'],round=q['rounded'],date=q['date'],src=q['source'],url=q['url'],origin=q['listing'],page=usable(q['list']),updated=q.get('modified') or '')
  tiny=x['verified'] and x['anylow']
  solo=any(features([p],c)['qualified'] for p in x['pairs'])
  result=dict(k=k,n=label,l=v.get('native') or x.get('native')or'',area=x['area'],cat=v.get('category',''),s=state,reason=reason,rank=v.get('rank',0),old=old.get('rank',0),oldname=old.get('name',''),r=x['r'],v=x['v'],c=x['avg'],adj=x['adj'],inc=x['bonus'],plus=x['confirmation'],t=x['score'],base=REFDICT[c],cf=x['avg_floor'],sf=x['score_floor'],compare=quality(x),low=x['anylow'],severe=x['severe'],broad=x['broad'],second=x['second'],numeric=x['rankable'],met=x['qualified'],flags=x['reasons'],solo=solo,primary=x['primary'],obs=[split(p)for p in x['pairs']])
  result['tick']=one_change(x,c)
  polished.append(result)
 unscored=[]
 for id0,val in d.items():
  if id0 in evidence:continue
  k=g.get(id0,id0)
  tag=trace.get(id0,'')
  if c=='tw' and (not val.get('lat')or val.get('off')):continue
  if tag in entries:
   assert k in entries
   msg='Duplicate listing from the same platform. The larger count represents this stop.'
   code='Alias'
  elif tag=='closed signal':msg='Source marked this listing closed or temporarily closed.';code='Closure flag'
  elif tag=='unlocated':msg='No dependable pin for the candidate.';code='No pin'
  elif tag=='outside':msg='Geographic screen removed this record.';code='Geography'
  elif tag=='repeat branch' or tag in ch:
   msg='Another listing for this brand or experience took priority.';code='Repeat'
  elif tag:
   msg=display_reason(tag);code='Scope'
  else:raise ValueError((id0,tag,k))
  old=prev.get(k,{})
  if not usable(val['url']):problems.append((c,id0,val['url']))
  unscored.append(dict(k=id0,cluster=k,n=val['name'],name=guide.get(k,[None,''])[1],r=val['r'],v=val['v'],area=val.get('area')or'',reason=msg,s=code,url=usable(val['url']),old=old.get('rank',0),date=val['date'],shown=extra_info(val)[2],rounded=extra_info(val)[1]))
 # If a previously ranked record disappeared during place-ID deduplication, record the old evidence separately for accountability.
 unlinked=[]
 for k,v in prev.items():
  if k in entries or any(k==p['cluster']or k==p['k']for p in unscored):continue
  unlinked.append(dict(k=k,cluster=k,n=v['name'],name='',r=v['rating'],v=v['reviews'],area=v['area'],s='Retired ID',reason='Earlier ID no longer represented. An updated listing may use another name or identifier.',url=usable(v['url']),old=v['rank'],date=v['date'],shown=v['shown'],rounded=v['rounded']))
 if problems:print('http problems',len(problems),problems[:2])
 summary=Counter(v['s']for v in unscored)
 assert len(polished)==m['pool'] and sum(len(p['obs'])for p in polished)==m['total']
 assert sum(int(p['met'])for p in polished)==m['eligible']
 assert sum(p['rank']>0 for p in polished)==m['size']
 assert m['prior']==len(prev)
 calibration=Counter(k['n']for k in load('checks/'+c+'.base2.json'))
 # Sensitivity to removing a platform everywhere. Hold visitor decisions fixed. Never add rejected records.
 loss={}
 for pk in ('g','c','t','j'):
  pr=[x for x in out if any(family(i['key'])==pk for i in x['sources'])]
  def retained(x):
   left=[a for a in x['sources']if family(a['key'])!=pk]
   return bool(left and features(left,c)['qualified'])
  loss[pk]=[len(pr),sum(not retained(x)for x in pr)]
 m.update(removed=summary,oldUnknown=len(unlinked),loss=loss,
          certain=sum(x['stable']and not x['different']and not x['second']and not x['roundrisk']and x['robust'] and not x['tick']for x in out),
          tickUp=sum(not x['met']and bool(x['tick'])for x in polished),
          affected=sum(x['loss']>0 for x in out),retired=len(prev)-m['carried'],
          singleHighest=sum(x['qualified']and len(x['pairs'])==1 and x['r']>=4.9 for x in rr),
          newlyCombined=sum(x['met'] and not x['solo'] for x in polished),
          counts=Counter(x['s'] for x in polished),beforeAny=sum(x['solo']for x in polished))
 dump(BASE/f'{c}.dossier.json',dict(meta=m,places=polished,excluded=unscored,old=unlinked,calibration=sorted(calibration.items())))
 print(c,len(polished),'incl',m['size'],'unscored',len(unscored),'retired',len(unlinked),summary,'loss',loss,flush=True)
if __name__=='__main__':
 for c in [k for k in sys.argv[1:] if not k.startswith('-')] or CITIES:generate_dossier(c,'--preview'in sys.argv)
