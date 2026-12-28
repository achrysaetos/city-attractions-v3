from audit import *
def short(c,*args):
 data,out,dis,s=get(c)
 rr={int(x) for x in args if x.isdigit()}
 rx=[re.compile(x,re.I) for x in args if not x.isdigit()]
 for i,d in enumerate(data):
  if i not in rr and not any(x.search(" ".join(d['alt'])) for x in rx):continue
  name=d['native'] or d['name'];addr=d['addr']
  print(i,name[:25],addr[:23],d['area'] or '-',d['g']+'*' if d['state']=='Review' else d['g']+'-'+d['allowed'],str(d['r'])+'/'+str(d['v']),('%.2f'%d['q']) if len(d['obs'])>1 else '')
 for k,v,t in out:
  if any(x.search(v['name']+(v.get('native') or '')) for x in rx):print('OUT',k,v['name'],t)
if __name__=='__main__': short(*sys.argv[1:])
