from decide import *
def replace(c,r):
 p=Path(c+'.picks.tsv')
 rows=lines(c,'picks')
 d={row[0]:row for row in rows}; names=('key','g','grade','en','local','tag','why','tip','url')
 for k,edits in r.items():
  assert k in d,k
  for field,txt in edits.items():
   assert txt.strip()
   if field!='url':assert ':' not in txt and ';' not in txt
   else:assert txt.startswith('https://') or txt=='-'
   d[k][names.index(field)]=txt
 p.write_text(''.join('\t'.join(d[row[0]])+'\n' for row in rows))
if __name__=='__main__':
 ch={}
 for ln in sys.stdin.read().splitlines():
  if not ln or ln.startswith('#'):continue
  key,field,txt=ln.split('|')
  ch.setdefault(key,{})[field]=txt
 replace(sys.argv[1],ch)
