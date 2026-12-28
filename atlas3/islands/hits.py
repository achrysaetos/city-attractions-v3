from intelligence import *
def hit(c,refs,pat=''):
 dd=docmap(c)
 if not pat:pat=os.getenv('PAT','')
 n=int(os.getenv('N',1));l=int(os.getenv('L',130));a=int(os.getenv('A',20));off=int(os.getenv('O',0));out=[]
 for ref in refs:
  if '|' in ref:ref,pat=ref.split('|',1)
  if ref not in dd:continue
  u=dd[ref];m,b=fetch(u)
  if m.get('code')!=200:print(ref,m.get('code'));continue
  d=tree(b);s=textbody(d)
  if c=='tw' and ref[0]=='a' and ref[1:].isdigit():s=s.split('Introduction ',1)[-1].split('More Information',1)[0]
  if not pat:hitlist=[s[off:off+l]]
  else:hitlist=[s[max(0,h.start()-a):h.end()+l]for h in re.finditer(pat,s,re.I)][off:off+n]
  z=' | '.join(hitlist)
  print(ref,z)
  out.append(z)
 return out
if __name__=='__main__':hit(sys.argv[1],sys.argv[2:])
