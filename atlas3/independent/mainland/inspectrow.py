from audit import *
def selected(c,*args):
 data,out,dis,s=get(c)
 rr={int(x) for x in args if x.isdigit()}
 rx=[re.compile(x,re.I) for x in args if not x.isdigit()]
 for i,d in sorted(enumerate(data),key=lambda x:-x[1]['v']):
  if i not in rr and not any(x.search(" ".join(d['alt'])) for x in rx):continue
  name=d['native'] or d['name'];addr=d['addr']
  print(i,d['key'],name,addr[:41] if addr else '-',d['area'],('/'.join(str(x) for x in (d['lat'],d['lon']))) if d['lat'] else '-',d['g']+':'+d['allowed'],float('%.2f'%d['q']), ' '.join(v['platform']+str(v['r'])+'/'+str(v['v']) for v in d['obs']))
 for k,v,t in out:
  if any(x.search(v['name']+(v.get('native') or '')) for x in rx):print('OUT',k,v['name'],t)
if __name__=='__main__': selected(*sys.argv[1:])
