from review import *
from intelligence import *
def audit(c):
 dd={o['key']:o for d in load(c)for o in d['obs']}
 refs=docmap(c)
 out=[]
 for k,u in refs.items():
  if not k.startswith('obsw'):continue
  ky=k[3:];m,b=fetch(u);d=dd.get(ky)
  if not m.get('code')==200 or not d:continue
  s=textbody(tree(b));p=re.search(r'Share Save (\d(?:[.]\d)?) [(] ([\d,]+) [)]',s)
  if not p:print('not parsed',k);continue
  r=float(p.group(1));v=int(p.group(2).replace(',',''))
  out.append((ky,d['name'],m['date'],u,r,v,d['r'],d['v'],'Same place page used for identity checks. Original pair retained.'))
 savetab(c+'.secondary.audit.tsv',out);print(c,len(out))
for c in sys.argv[1:]:audit(c)
