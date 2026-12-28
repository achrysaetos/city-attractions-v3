from v2 import *
def annotations(c):
 d=get_sources(c)
 g,exc,chain=decisions(c)
 rr=choose(c,d);pool={x['key']:x for x in rr}
 output=[];groups=defaultdict(list)
 for k,x in d.items():groups[g.get(k,k)].append(k)
 for k,x in list(d.items()):
  if not x.get('ta'):continue
  t='t'+str(x['ta'])
  if t not in d:continue
  y=d[t];a,b=g.get(k,k),g.get(t,t)
  if a==b or x.get('closed') or y.get('closed')or a in exc or b in exc:continue
  dist,sim=cmp({**x,'ta':None},y)
  cf1=bool(any(z.startswith('t')for z in groups[a]))
  cf2=bool(any(z.startswith(('w','d')) for z in groups[b]))
  outs=[d[z]for z in sorted(groups[a]+groups[b],key=lambda o:-d[o]['v'])]
  obs={}
  for u in outs:obs.setdefault(family(u['key']),u)
  f=features(get_pairs(obs.values()),c)
  active=bool(pool.get(a,{}).get('qualified')or pool.get(b,{}).get('qualified')or f['qualified'])
  risk=cf1 or cf2 or dist>300 or sim<77
  desc=f"{a} {b}|{round(dist)}|{round(sim)}|{x['name'][:30]}:{y['name'][:30]}|{x['r']}/{x['v']} {y['r']}/{y['v']}|{'+'.join(groups[a])} {'+'.join(groups[b])}|{(x.get('addr')or'')[:74]}|{(y.get('addr')or'')[:74]}"
  output.append((not active,risk,cf1 or cf2,a,b,desc))
 out=sorted(output)
 Path('checks/'+c+'.unjoined.tsv').write_text('\n'.join(str(i)+' '+('x'if conf else'?'if risk else ' ')+' '+row for i,(_off,risk,conf,a,b,row) in enumerate(out,1))+'\n')
 print(c,len(out),sum(not o[0]for o in out),sum(not o[0]and o[1]for o in out))
if __name__=='__main__':
 for c in ('sg','hk'):annotations(c)
