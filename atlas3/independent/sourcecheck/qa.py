"""Recreate inspection sets and show local source contexts. Does not fetch or copy the articles."""
from reconcile import *
from second import content,page,gzip,html
from functools import lru_cache
OUT=Path(__file__).resolve().parent
CODES_OK='sh os tw hk sg sz bj ky'.split()
class Inspect:
 def __init__(self,c):
  if c not in CODES_OK:raise ValueError(c)
  self.b=b=Review(c)
  self.c=c
  self.final=final={x['key']:x for x in js(ROOT/f'final/{c}.json')['rows']}
  active={x['key']:x for x in js(ROOT/f'candidate/{c}.json')}
  alias={o['key']:k for k,x in active.items()for o in x['obs']}
  resolve=lambda k:k if k in active else alias.get(k,k)
  self.d=defaultdict(lambda:defaultdict(list));self.add=defaultdict(list)
  for k,gs in b.extended().items():
   old=k;k=resolve(k)
   if k not in final:continue
   for u in sorted(b.direct[old],key=order):
    for i in b.units[u]:
     m=b.named[i];g=m['guide']
     if g in gs:self.d[k][g].append(m)
  for z in b.supplement():
   k=resolve(z['key']);g=z['guide']
   if k not in final or z['flag']!='=':continue
   self.d[k][g];self.add[k,g].append(z)
  self.fams={k:{b.guides[g]['family'] for g in self.d[k]} for k in final}
  self.single=[k for k in final if len(self.fams[k])==1]
  self.new=[k for k in final if self.d[k] and k not in b.picks and k not in self.single]
  # First digest by group, restricted to kept, multi-publisher records. 
  self.samp=[]
  for t in GROUPS:
   elig=[k for k,x in final.items()if k in b.picks and x['group']==t and len(self.fams[k])>=2]
   if elig:self.samp.append(min(elig,key=lambda k:hashlib.sha256((c+'/'+k).encode()).digest()))
  self.base=[(k,g) for k in self.single+self.new for g in sorted(self.d[k])]
  self.comparison=[(k,min(self.d[k],key=lambda g:hashlib.sha256((c+'/'+k+'/'+g).encode()).digest()))for k in self.samp]
  self.other=[(k,g)for k in self.final for g in sorted(self.d[k])if (k,g) not in self.base+self.comparison]
  self.target=self.base+self.comparison+self.other
  self.allpairs=self.target
 def two(self):
  # Extra comparison for branch and programme risks when only two publishers agree.
  return [(k,g) for k,g in self.other if self.final[k]['group'] in 'FRE' and len(self.fams[k])==2]
 def focus(self,targets):
  self.target=targets
  return self
 def open(self,targets):
  seen={(k,g)for c,k,g,u,v,r in rows(OUT/'checks.tsv')if c==self.c}
  return [pair for pair in targets if pair not in seen]
 def more(self,groups='',body=False):
  return self.open([(k,g)for k,g in self.other if self.final[k]['group'] in groups or (body and self.add[k,g])])
 def challenges(self,n=0):
  # Existing body search is only a lead. Review separately from positive links.
  flagged=set(self.b.scope)|{(z['key'],z['guide'])for z in self.b.supplement()}
  for k,units in self.b.linked.items():
   for u in units:
    for i in self.b.units[u]:flagged.add((k,self.b.named[i]['guide']))
  v=js(self.b.path/'body.json')
  self.terms={(k,g):t for k in self.final if len(self.fams[k])==n for g,t in v.get(k,[]) if (k,g)not in flagged and g in self.b.real and self.b.guides[g]['family']not in self.fams[k] and g not in self.d[k]}
  return self.open(list(self.terms))
 def leads(self):
  prev=''
  for i,(k,g)in enumerate(self.target,1):
   if k!=prev:print(k,self.final[k]['name']);prev=k
   print(i,g,end=' ')
   self.context(g,[self.terms[k,g]],70,20,1)
 def brief(self):
  prev=''
  for i,(k,g) in enumerate(self.target,1):
   x=self.final[k]
   if k!=prev:print(k,x['name'],x['addr'][:49]);prev=k
   m=self.d[k][g];b=self.add[k,g]
   label=' | '.join(z['sourceName']+' '+z['detail'] for z in m)+' '.join(z['name'] for z in b)
   print(i,g,label[:70],end=' ')
   self.context(g,[z['sourceName']for z in m]+[z['name']for z in b]+[z['searchName']for z in m]+[x['name'],x['native']]+x['aliases'],94,14,1)
 def ids(self,k,g):
  u=sorted({self.b.un[m['mention']]for m in self.d[k][g]},key=order)
  if self.add[k,g]:u.append('body')
  return ' '.join(u) or 'lead'
 def view(self,ixs=None,context=0,before=33,num=2,full=False):
  ixs=ixs if ixs is not None else range(1,len(self.base+self.comparison)+1)
  print(self.c,len(self.single),'one publisher',len(self.base),'articles w/new',len(self.comparison),'controls')
  for i in ixs:
   k,g=self.target[i-1];x=self.final[k];m=self.d[k][g];ids=self.ids(k,g);a=self.add[k,g]
   records=' | '.join(z['sourceName']+' '+z['detail'] for z in m)+' '.join(z['name']+' '+z['note']for z in a)
   print(i,k,('+'if k not in self.b.picks else '')+x['group'],x['name'],x['addr'][:50]if full or x['group']in'FRE'else x['area'],g,ids,records)
   if full:print(' ',x['native'],x['why'],self.b.guides[g]['title'],self.b.guides[g]['url'])
   if context:self.context(g,[z['sourceName']for z in m]+[z['name']for z in a]+[z['searchName']for z in m]+[x['name'],x['native']]+x['aliases'],context,before,num)
 @lru_cache(32)
 def text(self,g,fallback=False):
  p=self.b.path/'text'/(g+'.txt')
  t=p.read_text() if p.is_file() and not fallback else content(page(self.b,g))
  # Magazine lists can span several physical pages, still counted as one article.
  urls=self.b.guides[g].get('otherPages','').split()
  if urls:
   index={r[3]:r[1] for r in rows(self.b.home/'log/requests.tsv') if len(r)>4 and r[4]=='ok'}
   for url in urls:
    if url in index:
     with gzip.open(self.b.home/'downloads'/(index[url]+'.html.gz'),'rt',encoding='utf8') as f:
      t+='\n'+content(html.fromstring(f.read()))
  s=[];ix=[]
  for j,ch in enumerate(t):
   q=norm(ch);s.append(q);ix.extend([j]*len(q))
  return t,''.join(s),ix
 def context(self,g,terms,n=155,before=33,num=2,fallback=False):
  t,s,ix=self.text(g,fallback)
  queries=list(dict.fromkeys(norm(q)for q in terms if q and len(norm(q))>1))
  hits=[]
  for q in queries:
   for v in re.finditer(re.escape(q),s):
    at=ix[v.start()]
    if all(abs(at-p)>max(32,n//2) for p in hits):hits.append(at)
   if hits:break
  if not hits:print('  -?');return
  for p in hits[:num]:
   print(' ',p,t[max(0,p-before):p+n].replace('\n',' '))
 def query(self,i,term='',n=215,before=65,num=6):
  k,g=self.target[i-1]
  self.view([i],0 if term else n,before,num,True)
  if term:self.context(g,term.split('|'),n,before,num)
 def save(self,txt,start=1):
  file=OUT/'checks.tsv'
  hdr='city\tkey\tguide\tunits\tverdict\treason\n'
  old=file.read_text() if file.is_file()else hdr
  exist={tuple(line.split('\t')[:3])for line in old.splitlines()}
  lines=[]
  i=start
  for t in txt.strip().splitlines():
   if not t.strip():continue
   h,*r=t.split(' ',1)
   if h.isdigit():
    i=int(h);t=r[0]
   verdict='Direct'
   if t[0]in'~?!-':
    verdict={'~':'Related','?':'Unclear','!':'Former','-':'Incidental'}[t[0]]
    t=t[1:].strip()
   k,g=self.target[i-1];key=(self.c,k,g)
   assert key not in exist,key
   assert '\t'not in t and len(t)>8 and ';' not in t,t
   exist.add(key)
   lines.append('\t'.join((*key,self.ids(k,g),verdict,t))+'\n')
   i+=1
  file.write_text(old+''.join(lines))
  print('saved',len(lines),'thru',i-1,lines[-1])
 def summary(self):
  saved={(k,g):(v,r)for c,k,g,u,v,r in rows(OUT/'checks.tsv')if c==self.c}
  leads={(k,g) for c,k,g,u,v,r in rows(OUT/'checks.tsv')if c==self.c and u=='lead'}
  left=[]
  for i,p in enumerate(self.base+self.comparison,1):
   if p not in saved:left.append(i)
  outdated=set(saved)-set(self.allpairs)-leads
  print(self.c,'single',len(self.single),'multi-new',len(self.new),'base',len(self.base),'controls',len(self.comparison),'completed',len(saved),'remaining',left,'two-publisher remaining',len(self.open(self.two())),'additional F/R and body remaining',len(self.more('FR',True)),'leads',len(leads),'changed',sorted(outdated))
if __name__=='__main__':
 for c in sys.argv[1:] or CODES_OK:Inspect(c).summary()
