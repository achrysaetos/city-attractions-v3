from dossiers import *
def run(c,g='S',other='',state='Review'):
 q=load(c);tags=defaultdict(list)
 for i,r in q.items():
  if r['state']!=state or r['g'] not in g:continue
  if other and not any(h in r['allowed']for h in other):continue
  tag=(r['tags']or['-'])[0];tags[tag].append((i,r['name']))
 for t,v in sorted(tags.items(),key=lambda z:-len(z[1])):
  print(t,' '.join([i+':'+n[:13] for i,n in v]))
if __name__=='__main__':run(*sys.argv[1:])
