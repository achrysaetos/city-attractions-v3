from intelligence import *
def status(c):
 dd=docmap(c)
 rr=rows(c+'.status.tsv');existing={r[0]for r in rr}
 for ln in sys.stdin:
  if ln.startswith('#') or not ln.strip():continue
  vote,ref,keys,comment=ln.strip().split('|')
  assert vote in ('closed','open') and not re.search('[:;]',comment)
  u=dd.get(ref,ref);m,b=fetch(u);assert m.get('code')==200 and u.startswith('https://')
  for k in keys.split():
   assert k not in existing,k
   rr.append([k,vote,u,comment]);existing.add(k)
 savetab(c+'.status.tsv',rr)
if __name__=='__main__':status(sys.argv[1])
