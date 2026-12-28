"""Resolution and manual review aids for the fixed guide register. Indices are local to each city."""
from combine import *
import itertools
CODES={'=':'Direct','~':'Related','?':'Unclear identity','!':'Former or changed','$':'Wider area','-':'No link confirmed','x':'Excluded','o':'Outside scope'}
class Review(Book):
 def __init__(self,c):
  super().__init__(c)
  # A named place can be a useful landmark or a reference to a different activity.
  # Keep the original match for inspection, then withhold the individual article.
  self.scope={(k,guidekey(i)):reason for k,i,reason in rows(self.path/'scope.tsv')}
  assert all(i in self.real and reason for (k,i),reason in self.scope.items())
  self.original=set(self.pool)
  # A dedicated listing split from an earlier bundle is a reconsideration.
  self.prior_evidence={z['key']:k for k,v in self.pool.items()for z in v['obs']}
  addfile=self.path/'newpool.json'
  self.newpool={x['key']:x for x in js(addfile)} if addfile.is_file() else {}
  assert not self.original.intersection(self.newpool)
  for k,z in self.newpool.items():
   self.pool[k]=z;self.names[k]=z['name']
   for o in z['obs']:self.obs[o['key']]=k
  if c=='sh':
   sys.path.insert(0,str(self.home))
   from decisions import units,keyu,ab,basis,why
   self.mount(units)
   self.key=keyu.copy();self.rel=ab.copy();self.note=why.copy();self.basis={u:'Editorial check' for u in self.units};self.touched=basis.copy()
   self.flip();return
  self.suggest=js(self.path/'pairs.json')
  assert self.units
  cfg=js(self.path/'matcher.json')
  assert cfg['lock']==md(self.lock) and md(self.path/'units.json')==cfg['units'] and md(self.path/'pairs.json')==cfg['pairs']
  self.exacts=js(self.path/'exact.json')
  br=js(self.path/'bridges.json')
  self.after=defaultdict(set);self.bykey=defaultdict(list)
  for k,v in br.items():
   if len(v)>18:continue
   for u in v:self.after[u].update(set(v)-{u})
  self.caution=defaultdict(list)
  for i,s in self.named.items():
   for z in self.issues[s['guide']]:
    f=norm(z['name']);names={norm(s[k])for k in ('sourceName','searchName')if s[k]}
    if f and (any(f in n or n in f for n in names)):self.caution[self.un[i]].append(z)
  for u,prs in self.suggest.items():
   for j,(sc,k,et,at,q,w)in enumerate(prs):self.bykey[k].append((sc,u,j+1,et,at))
  for vs in self.bykey.values():vs.sort(key=lambda p:(-p[0],order(p[1])))
  self.key={};self.rel={};self.note={};self.basis={};self.touched={};self.chain={}
  for u,prs in self.suggest.items():
   self.key[u]='';self.rel[u]='-';self.note[u]='';self.basis[u]='Search';self.chain[u]=u
   if not prs:continue
   sc,k,et,at,q,w=prs[0];cat=self.pool[k]['g']
   if sc>=74:self.key[u]=k;self.rel[u]='?'
   # Conservative literal-name and matching address rule. It never admits a destination.
   if u in self.caution or cat!=u[0] or sc<102 or at in ('other postal','other unit','check number') or len(q)<(3 if re.search(r'[\u3040-\u9fff]',q)else 6):continue
   if len(prs)>1 and prs[1][0]>=sc-6:continue
   if cat in 'FR' and at not in ('unit','address','postal','street','block'):continue
   if cat in 'FR'and at!='unit'and sc<110:continue
   if (et=='exact'and(len(self.exacts.get(u,[]))==1 or at=='unit'))or(et=='variant'and at in ('unit','postal','block','street','address')):
    self.key[u]=k;self.rel[u]='=';self.basis[u]='Literal name and address'if at and at!='unit only' else 'Literal name, no competitor'
  self.auto={u:(self.rel[u],self.key[u])for u in self.units}
  for path in sorted(self.manual.glob('*.txt')):self.resolve(path.read_text(),path.name,allow=path.name.startswith('z'))
  self.flip()
 def targets(self,s,t=''):
  if type(s)!=str:return s
  out=[]
  for v in re.split(r'[,/ ]+',s):
   if not v:continue
   if v.startswith('G'):out.append(self.un[guidekey(v)]);continue
   if v[0]in GROUPS:t=v[0]
   out+=seq(v,t)
  return out
 def resolve(self,text,src='manual',allow=False):
  t=''
  for r in text.splitlines():
   r=r.strip()
   if not r or r.startswith('#'):continue
   if r.startswith('['):t=r[1];continue
   z,sel,*more=r.split(maxsplit=2);reason=' '.join(more)
   for part in z.split('/'):
    if part[0]in GROUPS:t=part[0]
    data=self.targets(part,t)
    for u in data:
     assert u in self.key,(u,r)
     if u in self.touched and not allow:raise AssertionError((u,r,self.touched[u]))
     if sel[0]=='@':
      v=self.targets(sel[1:],t)[0];code=self.rel[v];k=self.key[v];self.chain[u]=self.chain[v];reason=reason or self.note[v]
     else:
      code=sel[0]if sel[0]in CODES else '=';k=sel[1:]if sel[0]in CODES else sel
      if k.isdigit():k=self.suggest[u][int(k)-1][1]
      if k.startswith('*'):k=self.picked(k[1:])
     assert (k and k in self.pool)or(not k and code!='='),(u,r,k)
     self.key[u]=k;self.rel[u]=code;self.note[u]=reason;self.basis[u]='Editorial check'
     self.touched[u]=[src,r]
 def flip(self):
  self.direct=defaultdict(set);self.linked=defaultdict(set);self.onlyref=defaultdict(set)
  for u,k in self.key.items():
   if not k:continue
   if self.rel[u]=='=':
    if self.fam[u]:self.direct[k].add(u)
    else:self.onlyref[k].add(u)
   elif self.rel[u]in '~$?!':self.linked[k].add(u)
 def supplement(self):
  return [dict(key=k,guide=guidekey(i),flag=('~' if (k,guidekey(i)) in self.scope else flag),name=label,note=self.scope.get((k,guidekey(i)),note))for k,gs,flag,label,note in rows(self.path/'extra.tsv')for i in gs.split()]
 def extended(self):
  out={k:self.articles(k) for k in set(self.direct)|set(self.picks)}
  for z in self.supplement():
   k=z['key'];g=z['guide'];assert g in self.real and z['flag'] in CODES and k in self.pool,z
   if z['flag']=='=':out.setdefault(k,set()).add(g)
  return out
 def breakdown(self):
  ext=self.extended();print('Direct',sum(bool(self.direct[k])for k in self.picks),'incl. body',sum(bool(ext[k])for k in self.picks))
  for g in GROUPS:
   vs=[k for k in self.picks if self.picks[k]['group']==g]
   print(g,len(vs),sum(bool(self.direct[k])for k in vs),sum(bool(ext[k])for k in vs),sum(len({self.guides[x]['family']for x in ext[k]})>=2 for k in vs))
 def articles(self,k):
  return {self.named[m]['guide']for u in self.direct[k]for m in self.units[u]if self.named[m]['guide']in self.real and (k,self.named[m]['guide']) not in self.scope}
 def families(self,k):
  return {self.guides[i]['family']for i in self.articles(k)}
 def picked(self,j):
  if type(j)==str and j in self.picks:return j
  return list(self.picks)[int(j)-1]
 def rank(self,k):return list(self.picks).index(k)+1
 def quick(self):
  print(self.c,'manual',len(self.touched),'link states',counts(self.rel.values()),'lead groups',len(self.units),'pool records',len(self.pool))
  for t in GROUPS:
   ps=[k for k,x in self.picks.items()if x['group']==t]
   print(t,len(ps),'picks',sum(bool(self.direct[k])for k in ps),'direct',sum(any(u in self.touched for u in self.direct[k])for k in ps),'checked','pool',sum(bool(u)for k,u in self.direct.items()if self.pool[k]['g']==t))
 def facts(self,u,limit=28,adr=0,more=False):
  lead=self.title[u]
  return u+('^' if not self.fam[u]else '·'+str(len(self.fam[u]))if len(self.fam[u])>1 else '')+('!'if self.caution.get(u)else'')+' '+clip(lead,limit)+(('@'+self.detail[u][:adr])if adr and self.detail[u]else'')+(' '+' '.join(short(i)for i in self.units[u])if more else'')
 def pp(self,vs,m=17,detail=False):
  sc,k,et,at,q,w=vs
  return ('*'+str(self.rank(k)) if k in self.picks else '+'if self.pool[k]['band'] else '')+k+' '+self.names[k][:m]+('/'+clip(self.pool[k]['native'],16)+' '+clip(self.pool[k]['addr'],31) if detail else'')+' '+str(round(sc))+(':'+at if at else'')
 def show(self,v,t='',low=72,n=2,size=24,ad=16,more=False,full=False,group=False):
  for u in self.targets(v,t):
   if u not in self.units:print('?',u);continue
   nx=sorted(self.after[u],key=order)
   print(self.facts(u,size,ad,more)+('~'+','.join(nx[:5]) if group and nx else '')+' '+(self.rel[u]+' 'if u in self.touched or self.rel[u]=='=' else '')+' / '.join(self.pp(entry,size,full)for entry in [z for z in self.suggest[u]if z[0]>=low][:n]))
 def details(self,v,t='',n=2):
  for u in self.targets(v,t):
   print(u,self.rel[u],self.key[u],self.note[u])
   for i in self.units[u]:
    m=self.named[i];g=self.guides[m['guide']]
    print('',short(i),m['sourceName'],m['detail'],g['family'],(g['modified'] or g['published'])[:7])
   for z in self.caution.get(u,[]):print(' !',z['name'],z['reason'])
   for sc,k,et,at,q,w in self.suggest[u][:n]:print('',str(sc),et,at,q,w,self.display(k,True))
 def impact(self,t='',minfam=2,start=0,stop=9999,ps='no',untouched=True,ref=False,**kw):
  arr=[u for u in self.units if u[0]in (t or GROUPS)and start<=int(u[1:])<=stop and (not untouched or u not in self.touched)and (ref or self.fam[u])and len(self.fam[u])>=minfam and (ps=='all'or self.key[u]not in self.picks or self.rel[u]!='=')]
  self.show(arr,**kw)
 def reverse(self,t='',sel='',minimum=83,skip='',adr=0,n=8,include=False,showid=True,how='all',width=20):
  if not sel:ks=list(self.picks)
  elif isinstance(sel,str):ks=[self.picked(z)if z[0].isdigit()else z for z in sel.split()]
  else:ks=sel
  for k in ks:
   x=self.pool[k]
   if x['g'] not in(t or GROUPS):continue
   ids=self.direct[k]
   if skip=='hit'and ids or skip=='checked' and any(u in self.touched for u in ids):continue
   hdr=('P'+str(self.rank(k))if k in self.picks else '+')+(' '+k if showid else '')+' '+self.names[k][:width+5]
   if adr:hdr+='@'+clip(x['addr'],adr)
   lines=[]
   for sc,u,num,et,at in self.bykey[k]:
    if sc<minimum or self.rel[u]=='='and how=='open'or (not self.fam[u]and not include)or (how=='todo' and u in self.touched):continue
    if how=='direct' and u not in ids:continue
    code=self.rel[u] if self.key[u]==k else '>' if self.rel[u]=='='else '.'
    flag='!'if u in self.touched else ''
    lines.append((code+flag+self.facts(u,width,adr)+(''if num==1 else'['+str(num)+']')+(':'+at if at else ':'+str(round(sc)))))
   if how=='todo'and not lines:continue
   print(hdr+'  '+(' | '.join(lines[:n])+(' +'+str(len(lines)-n)if len(lines)>n else'')))
 def notices(self,q='',picks=False):
  for u,v in self.caution.items():
   if q and not re.search(q,self.title[u],re.I)or picks and self.key[u]not in self.picks:continue
   print(u,self.title[u],self.rel[u],self.key[u],v[0]['reason'])
if __name__=='__main__':
 for c in sys.argv[1:]:Review(c).quick()
