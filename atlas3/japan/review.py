from city import *
D=Path('edit')
D.mkdir(exist_ok=True)
def codes(c,update=False):
 p=D/f'{c}.ids'
 lookup=dict(rows(p,True));used=set(lookup.values())
 if update:
  Q=candidates(c)
  for k in sorted(Q,key=lambda k:(Q[k]['state']!='Review','ASREFX'.index(Q[k]['g']),-Q[k]['v'],k)):
   if k not in used:lookup[str(len(lookup)+1)]=k
  tab(p,lookup.items())
 return lookup
def refresh(c):
 lookup=codes(c,True);pool=candidates(c); done=statuses(c)
 bykey={k:i for i,k in lookup.items()}; old=candidates(c,'screen')
 for g in ('A','S','R','E','F','X'):
  Q=sorted([r for r in pool.values() if r['g']==g and r['state']=='Review'],key=lambda r:-r['v'])
  print(c,g,len(Q),sum(r['key']not in done for r in Q))
  lines=[]
  for r in Q:
   k=r['key'];a=bykey[k];suffix='+'if k not in old else ''
   if k in done:continue
   d=r['name']; p=r['obs'][0]['platform'];m=r['area']or'?'
   t=','.join(r['tags'])
   lines.append(f"{a} {r['r']}/{r['v']}{p} {d[:80]} [{m}]{suffix}")
  (D/f'{c}{g}').write_text('\n'.join(lines)+'\n')
def inspect(c,ids,w='v'):
 K=codes(c);want=[K.get(t,t) for t in ids.split()]
 Q=candidates(c)
 for b,k in zip(ids.split(),want):
  if k not in Q:print('missing',b,k);continue
  r=Q[k]; z=r
  print(b,label(r),r['area'],r['native'],r['allowed'],r['state'] if r['state']!='Review'else '')
  if 'v'in w:print('  ',r['addr'][:145],', '.join(r['tags'])[:112])
  if 'u'in w:print('  ',r['url'],r['web'])
  if 'o'in w:
   for o in r['obs']:print(' ',o['key'],o['r'],o['v'],o['name'][:62],o.get('lat'),o.get('lon'))
  if 'm'in w:
   print('  ',r['lat'],r['lon'],r['proof'])
   if r['lat']:print('  ',' / '.join(f"{d}m {t[3]} {t[4]} {t[0]}" for d,t in near(c,r,35)[:6]))
def loadbook(c):
 ids=codes(c);Q=candidates(c)
 def kkey(ks):return ' '.join(ids.get(k,k) for k in ks.split())
 def group(name):
  for block in sorted(D.glob(c+'.'+name+'.*')):
   for line in block.read_text().splitlines():
    if not line.strip() or line.lstrip().startswith('#'):continue
    vals=line.split('|');vals=[q.strip() for q in vals]
    vals[0]=kkey(vals[0]);yield vals
 picks=list(group('pick'));drops=list(group('drop'))
 dupl=Counter([r[0]for r in picks]+[k for ks,msg in drops for k in ks.split()])
 if max(dupl.values(),default=0)>1:print('repeat',[(k,v)for k,v in dupl.items()if v>1]);raise ValueError('repeated key')
 for selection in picks:
  assert len(selection)==9,selection
  k,g,grade,name,native,tag,why,tip,u=selection
  assert grade in ['22','21','12']and g in 'ASFRE' and not re.search('[;:]',''.join(selection[3:8])),selection
  if k not in Q or Q[k]['state']!='Review' or Q[k]['g']!=g:print('CHECK',k,g,name,Q.get(k,{}).get('reason','missing'))
  assert native!='-',selection
  assert u=='-' or u.startswith('https://'),u
 for ks,msg in drops:assert not re.search('[;:]',msg),msg
 tab(c+'.picks.tsv',picks);tab(c+'.reject.tsv',drops)
 print(c,len(picks),'picks',sum(len(row[0].split())for row in drops),'drops')
if __name__=='__main__':
 args=sys.argv[1:]
 if not args:args=list(cities)
 if args[0]=='q': inspect(args[1],args[2],args[3] if len(args)>3 else 'v')
 else:
  for c in args:
   if list(D.glob(c+'.pick.*')) or list(D.glob(c+'.drop.*')):loadbook(c)
   refresh(c)
