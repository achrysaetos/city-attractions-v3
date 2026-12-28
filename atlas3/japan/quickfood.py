from dossiers import *
def quickfood(c,nums=''):
 q=remaining(c,'F')
 for n in (nums.split() if nums else q):
  r=q.get(n)
  if r is None:print(n,'decided');continue
  a=re.sub(r'Japan, 〒[\d-]+ Kyoto, \w+ Ward, ','',r['addr']).split(' Ward,')[0].split(' Ward Kyoto')[0].split(', Kyoto,')[0]
  o=r['obs'];types=[t for t in r['tags']if 'restaurant' in t.lower()or 'cafe'in t.lower()or'bar'in t.lower()or 'Japanese'==t][:1]or r['tags'][:1]
  print(n,r['name'][:19],types[0][:16]if types else'-',a[:21],','.join(f"{d['r']}/{d['v']}"for d in o))
if __name__=='__main__':quickfood(*sys.argv[1:])
