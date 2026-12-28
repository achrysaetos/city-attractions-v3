import itertools
def cc(i,exp='//main//h2'):
 return [compress(string(el)) if not isinstance(el,str) else compress(el) for el in article(i).xpath(exp)]
def sel(i,exp,r=''):
 a=cc(i,exp)
 return [a[int(k)-1]for k in ids(r)] if r else a
def seqq(n,exp):
 got=[]
 for el in article(n).xpath(exp):
  if not string(el):continue
  got.append(el)
 yield from got
def deindex(s):
 return re.sub(r'^\s*(?:#\s*)?[0-9]{1,3}[.、:：｜｜)）/-]\s*','',s).strip()
def des(s):
 return re.split(r'\s*[–—]\s+|\s+[-｜]\s+',s)[0].strip()
def follow(el,until=('h2','h3','h4')):
 return [compress(string(z)) for z in itertools.takewhile(lambda z:z.tag not in until,el.itersiblings())if isinstance(z.tag,str)and string(z)]
def numbered(n,types,path,r='',fx=deindex,swap=None,**kw):
 z=sel(n,path,r)
 G(n,types,[(swap or {}).get(i,fx(s)) for i,s in enumerate(z,1)],**kw)

