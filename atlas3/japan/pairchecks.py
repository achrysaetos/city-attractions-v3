from dossiers import *
def compare(c,s):
 q=load(c)
 for group in s.split():
  y=[q[i] for i in group.split('/')]
  print(group,end=' ')
  for r in y:
   addr=r['addr'].replace('Japan, ','').replace(' Chome','').replace('−','-')
   words=re.findall(r'(?:\d+-)+\d+|[0-9]+[FB]|[Ｂ０-９Ｆ]{2,}',addr)
   print(f"{r['name'][:17]}: {' '.join(words) or addr[:15]} {r['web'].split('/')[2][:10] if r['web'].startswith('http') else ''} {r['placeid'][-5:] if r['placeid'] else ''} "+','.join(o['platform']for o in r['obs']),end=' | ')
  print()
if __name__=='__main__':compare(*sys.argv[1:])
