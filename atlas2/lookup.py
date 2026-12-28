from rank import *
c=sys.argv[1]
D=all_rows(c)
def details(ids):
 for k in ids:
  a=D.get(k)
  if not a:print(k,'unknown');continue
  print(k,a['name'][:63],str(a.get('native') or '')[:35],str(a.get('cat'))[:63],str(a.get('addr',''))[:62],str(a.get('desc',''))[:48],str(a.get('status',''))[:49],a['lat'],a['lon'])
if __name__=='__main__':details(sys.argv[2:])
