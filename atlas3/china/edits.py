from map_seed import *
def edits(c,first,last,src):
 p=Path('desk/'+c+'-edits.txt')
 out={}
 if p.is_file():out={int(k):v for k,v in [s.split(' ',1) for s in p.read_text().splitlines() if s]}
 for i in range(first,last+1):out[i]='*'
 for s in src.splitlines():
  if not s or s.startswith('#'):continue
  num,v=s.split(' ',1)
  if ',' in num:
   for k in num.split(','):out[int(k)]=v
  else:out[int(num)]=v
 p.write_text(''.join(f'{i} {v}\n' for i,v in sorted(out.items())))
 make(c)
if __name__=='__main__':edits(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.stdin.read())
