from query import *
@functools.lru_cache(None)
def geo(c):return json.load(open('../common/geo/'+c+'-poi.json'))
def findgeo(c,pat):
 return [a for a in geo(c) if re.search(pat,' '.join(a[3:5]),re.I)]
def writepins(c,rows):
 p=Path(c+'.pins.tsv')
 pins={s.split('\t')[0]:s for s in p.read_text().splitlines()} if p.is_file() else {}
 for line in rows.splitlines():
  if not line.strip():continue
  k,n,note=line.split('|')
  z=next(x for x in geo(c) if x[0]==n)
  url='https://www.openstreetmap.org/'+('node' if n[0]=='n' else 'way')+'/'+n[1:]
  print(k,n,z[3],note)
  pins[k]='\t'.join(map(str,[k,*z[1:3],url,note]))
 p.write_text('\n'.join(pins.values())+'\n')
if __name__=='__main__':
 c=sys.argv[1]
 if len(sys.argv)==3:
  for a in findgeo(c,sys.argv[2]):print(*a[:7])
 else:writepins(c,sys.stdin.read())
