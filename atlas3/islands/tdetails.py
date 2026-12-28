from intelligence import *
def show(refs):
 dd=docmap('tw')
 for ref in refs:
  r='a'+ref if ref.isdigit() else ref
  m,b=fetch(dd.get(r,r))
  if m.get('code')!=200:print(r,m.get('code'));continue
  d=tree(b);s=textbody(d)
  if r[0]=='a' and r[1:].isdigit():s=s.split('Introduction ',1)[-1].split('More Information',1)[0]
  print(r,s[int(os.getenv('FROM',0)):][:int(os.getenv('LEN',675))])
if __name__=='__main__':show(sys.argv[1:])
