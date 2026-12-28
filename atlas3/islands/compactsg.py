from sgpick import *
for arg in sys.argv[1:]:
 k,terms=arg.split(':',1);s=guide(k)
 for term in terms.split('|'):
  offset=int(os.getenv('A',0));limit=int(os.getenv('L',100));start=int(os.getenv('PRE',22))
  if term.startswith('-'):offset=-1;term=term[1:]
  m=[i for i in re.finditer(term,s,re.I)];
  if not m or offset>=len(m):print(k,term,'-');continue
  i=m[offset];print(k,s[max(0,i.start()-start):i.end()+limit])
