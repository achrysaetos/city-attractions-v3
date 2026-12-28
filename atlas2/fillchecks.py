from official import *
from assist import append
chosen={'os':'w5351720 w5026872 t3788889 w1252488','ty':'w186795 w5362779 w186675 w3610696 w6682748 w270425 w565780','hk':'w1255623 w415394 c81946','sg':'w8477685 w991425 w212877 w1076639 w212953 w571767 w212813 w1785374 w1836712'}
if __name__=='__main__':
 last={}
 for c,ks in chosen.items():
  d=all_rows(c)
  for k in ks.split():
   a=d[k];u=valid(a.get('website'))
   if not u:
    print(c,k,a['name'][:15],'no site',a.get('cat',[''])[0:1]);continue
   host=urlsplit(u).hostname
   if not meta(u).exists() and 'fetch' in sys.argv:
    time.sleep(max(1.9,last.get(host,0)+13-time.time()));visit(u);last[host]=time.time()
   if not meta(u).exists():continue
   r=load(meta(u));print(c,k,host,r['status'],(r.get('title')or'')[:54],str(r.get('alerts')or'')[:64])

