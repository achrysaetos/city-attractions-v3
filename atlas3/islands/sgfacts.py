from sgpick import *
def fact(k,pat):
 s=guide(k)
 left=int(os.getenv('A',35));right=int(os.getenv('L',115));n=int(os.getenv('N',3));skip=int(os.getenv('I',0));prev=-1
 out=[]
 for m in re.finditer(pat,s,re.I):
  if skip:skip-=1;continue
  if m.start()<prev:continue
  out.append(s[max(0,m.start()-left):m.end()+right]);prev=m.end()+right
  if len(out)>=n:break
 print(k,' | '.join(out))
if __name__=='__main__':
 for a in sys.argv[1:]:
  if '|' in a:k,pat=a.split('|',1)
  else:k=a;pat=os.getenv('PAT','.')
  fact(k,pat)
