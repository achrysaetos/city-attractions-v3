from model import *
for c in names:
 a=read(root/f'checks/preview/{c}.json')
 b={x['key']:x for x in read(root/f'screen/{c}.json')}
 new={x['key']for x in read(root/f'new/{c}.add.json')}
 lines=[]
 for x in a:
  if not any(o['key']in new for o in x['obs']):continue
  old=b.get(x['key'],{})
  status='NEW'if not old and x['band']else'PASS'if not old.get('band')and x['band']else'LOST'if old.get('band')and not x['band']else'OK'if x['band']else'LOW'
  lines.append((status,x['key'],x['g'],x['name'],x['r'],x['v'],round(x['q'],3),x['area'],x['allowed']or'-'))
 (root/f'checks/{c}.additions.tsv').write_text(''.join('\t'.join(map(str,r))+'\n'for r in sorted(lines)))
 print(c,', '.join(t+' '+k+' '+n[:20] for t,k,g,n,*r in sorted(lines)if t in ['PASS','LOST']))
