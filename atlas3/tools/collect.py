"""Preserve and test the screened first pass. Author corrections in staging, never change frozen team inputs."""
from quality import *
import shutil
from datetime import datetime,timezone
inputs='seeds.tsv challenge.tsv types.tsv picks.tsv reject.tsv discovery.tsv pins.tsv status.tsv join.tsv rename.tsv add.json amend.json address.tsv'.split()
def check(c,arr,excluded,strict=True):
 bykey=aliasindex(arr,excluded)
 refs=set(bykey)|set(a['key']for _,a,w in excluded)|set(k for k,_,w in excluded)
 flags=[]; errors=[]
 def warn(problem,*etc):flags.append([problem]+list(etc))
 def err(problem,*etc):errors.append([problem]+list(etc))
 seeds=tsv(teamfile(c,'seeds.tsv'));ques=tsv(teamfile(c,'challenge.tsv'))
 if len(ques)!=len(seeds):err('challenge rows',len(ques),len(seeds))
 seen=set()
 for row in ques:
  if len(row)!=3:err('challenge format',*row);continue
  i,ks,why=row
  if not i.isdigit()or int(i)not in range(1,len(seeds)+1)or i in seen:err('question index',*row);continue
  seen.add(i)
  if ks=='-' and why=='-':warn('unexplained gap',i,seeds[int(i)-1][1]);continue
  for k in ks.split():
   if k!='-'and k not in refs:err('untraced challenge',k,i,seeds[int(i)-1][1])
 for suffix,n in [('pins.tsv',5),('status.tsv',4),('types.tsv',2),('reject.tsv',2),('discovery.tsv',6),('rename.tsv',2)]:
  for row in tsv(teamfile(c,suffix)):
   if len(row)!=n:err('columns',suffix,*row);continue
   if suffix=='discovery.tsv'and (not row[2].startswith(('http://','https://'))or not re.match(r'^2026-12-2[67]$',row[3])):warn('discovery',*row)
   if suffix=='types.tsv' and row[1] not in 'ASFRXE':err('type letter',*row)
   if suffix in ('pins.tsv','status.tsv') and not row[-2].startswith(('https://','http://')):warn('evidence URL',*row)
   for k in (row[5] if suffix=='discovery.tsv' else row[0]).split():
    if k not in refs and k!='-':warn('unmatched '+suffix,k,*row[:2])
 picks=tsv(teamfile(c,'picks.tsv'))
 sel={};gk=defaultdict(list)
 for row in picks:
  if len(row)!=9:err('pick format',*row);continue
  k,g,grade,name,native,tag,why,tip,site=row
  if k not in bykey:err('pick missing',*row[:4]);continue
  x=bykey[k]
  if x['key']!=k:err('key changed',k,x['key'],name);continue
  if k in sel:err('pick repeated',k,name)
  sel[k]=row
  if grade not in GRADES:err('grade',grade,k)
  if g!=x['g']:err('type',k,name,g,x['g'])
  if x['state']!='Review' or not x['band']:err('failed',k,name,x['state'],x['reason'],x['g'],g)
  if x.get('off'):warn('edge',k,name,x.get('off'),x['area'])
  if not re.match(r'^[a-z][a-zA-Z0-9_]+$',k):warn('key pattern',k)
  if not name or not tag or not why or not tip or any(q=='-'for q in [name,tag,why,tip]):err('note missing',k,name)
  if site!='-'and not re.match('^https?://',site):err('site',k,site)
  if not x.get('proof')or not x['proof'].startswith(('https://','http://')):err('pin source',k,x.get('proof'))
  if not x['area']:err('district',k)
  if re.search(r'[:;：；]|—',why+tip):warn('style',k,name)
  if re.search('(?:all day|open daily|hours|closed|lockers|reser|only|entry|ticket|photo|tempor|schedule|renovat|limited|available|booking|^[0-9])',tip,re.I):warn('operation',k,name,tip)
  if c not in ('sg','hk')and native=='-':warn('no local text',k,name)
  if len(name)>52 or len(why)>212 or len(tip)>204 or len(why)<45 or len(tip)<28:warn('note length',k,name,len(why),len(tip))
  if x['lat']and x['lon']:gk[(round(x['lat'],5),round(x['lon'],5))].append(k)
  risks=concerns(c,x)
  if risks:warn('risk',k,name,' '.join(risks))
  if x['state']=='Review':
   try:rankone(c,x,row)
   except Exception as e:err('ranking',k,str(e)[:110])
 for q,keys in gk.items():
  if len(keys)>1:warn('same pin',*keys,q)
 for row in tsv(teamfile(c,'reject.tsv')):
  k=row[0]
  for el in k.split():
   if bykey.get(el,{}).get('key') in sel:warn('overlap',el,*row)
 if len(picks)>500:err('over maximum',len(picks))
 savefile(root/'qa'/f'{c}.team-errors.tsv',errors)
 savefile(root/'qa'/f'{c}.team-flags.tsv',flags)
 print(c,'picks',len(picks),'counts',Counter(r[1]for r in picks if len(r)>1),'errors',len(errors),'checks',len(flags),flush=True)
 for row in errors[:6]:print('!',row[:5],flush=True)
 if strict and errors:raise ValueError(c+' unresolved items')
 return errors
def now():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def hashfile(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def freeze(c):
 dst=root/'blind'/c
 assert not dst.exists(),dst
 assert not any((root/'staging').glob(f'{c}.*')),('adjudication before freeze',c)
 output=root/'checks'/'preview'
 before={p:hashfile(p)for p in [teamfile(c,suffix)for suffix in inputs]+[field(c,suffix,'new')for suffix in inputs] if p.exists()}
 export(c,'all','checks/preview')
 arr,ex,_=load(c)
 errs=check(c,arr,ex,False)
 if errs and '--pending'not in sys.argv:raise ValueError('unresolved')
 dst.mkdir()
 for layer in ['team','root','review']:(dst/layer).mkdir()
 for p,h in before.items():
  assert hashfile(p)==h,(c,p,'edited during freeze')
  dest=dst/('root' if p.parent.name=='new' else 'team')/p.name
  shutil.copyfile(p,dest)
 for ext in ['tsv','json','out.json','duplicates.json']:
  f=output/f'{c}.{ext}'
  shutil.copyfile(f,dst/'review'/f.name)
 savefile(dst/'pending.tsv',errs)
 write(dst/'frozen.json',dict(city=c,time=now(),digests={str(p.relative_to(dst)):hashfile(p)for p in sorted(dst.rglob('*'))if p.is_file()}))
 print('FROZEN',dst,flush=True)
def verify(c):
 dst=root/'blind'/c
 dig=read(dst/'frozen.json')['digests']
 broken=[p for p,sig in dig.items() if hashfile(dst/p)!=sig]
 changed=[p for p,sig in dig.items()if p.startswith('team/')and hashfile(root/teams[c]/Path(p).name)!=sig]
 assert not broken and not changed,(c,broken,changed)
def preview(c):
 export(c,'all','checks/preview')
 arr,ex,_=load(c)
 check(c,arr,ex,False)
if __name__=='__main__':
 for c in sys.argv[2:]:
  if c not in names:continue
  dict(freeze=freeze,preview=preview,verify=verify)[sys.argv[1]](c)

