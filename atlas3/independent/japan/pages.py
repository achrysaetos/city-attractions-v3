from rv import *
from cache import records
from urllib.parse import unquote
rg=sys.argv[2] if len(sys.argv)>2 else 'ASFER'
dd={m['url'].rstrip('/'): (q.stem[:6],m.get('status')) for q,m in records()}
for i,(k,n) in enumerate(p.items()):
 if n[1] not in rg:continue
 print(i,*dd.get(n[-1].rstrip('/'),('--','')),unquote(n[-1])[:88])
