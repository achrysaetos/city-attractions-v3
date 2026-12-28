from intelligence import *
def main(c,out):
 d=docmap(c);rs=rows(c+'.links');seen={u:k for k,u in d.items()};to=[]
 for ln in sys.stdin:
  ln=ln.strip()
  if not ln or ln.startswith('#'):continue
  if ' ' in ln:k,u=ln.split(' ',1)
  else:k=ln;u=d[k]
  assert not re.search('facebook[.]|instagram[.]|imenu[.]|twitter[.]|booking[.]|inline[.]app|line[.]me|login|weibo[.]|top-rated[.]online',u),(k,u)
  if u not in seen:
   assert k not in d,k
   rs.append([k,u]);seen[u]=k;d[k]=u
  elif seen[u]!=k:
   print('duplicate',k,seen[u])
  m,b=fetch(u)
  if m.get('code')==503 and os.getenv('RETRY'):
   _,mp,bp=paths(u)
   if not mp.with_suffix('.503').exists():
    mp.rename(mp.with_suffix('.503'));m={}
  if not m.get('code'):to.append(u)
 savetab(c+'.links',rs);write_urls(out,to)
if __name__=='__main__':main(*sys.argv[1:])
