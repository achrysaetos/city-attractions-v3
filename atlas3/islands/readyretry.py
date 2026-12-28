from sgpick import *
u2k={u:k for k,u in getdocs().items()}
for file in sys.argv[1:]:
 for line in open(file):
  u=line.strip();m,b=fetch(u)
  if m.get('code')==503 and u in u2k and not paths(u)[1].with_suffix('.503').exists():print(u2k[u])
