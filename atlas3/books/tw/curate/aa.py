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


def byheading(n,path='//article',tag='h3'):
 a=article(n).xpath(path)[0]
 full=string(a);p=0;index=[]
 for t in a.xpath('.//'+tag):
  s=string(t)
  if not s:continue
  p=full.index(s,p);index.append((s,p));p+=len(s)
 for j,(s,start)in enumerate(index):
  yield s,full[start+len(s):index[j+1][1]if j+1<len(index)else len(full)].strip()
def tglist(n):
 for h,s in byheading(n):
  m=re.search(r'(?:Area|Where|Branches|Xinyi|Zhongshan): (.+?)(?= (?:Nearest MRT|MRT|Closest MRT|Times|Hours|Price|Queue tip|Booking|More):|$)',s)
  yield deindex(h),m[1].strip(' .')if m else ''
def tgmeal(n,count,ad=None,swap=None,extra=(),skip=(),**kw):
 z=[((swap or {}).get(i,h),(ad or {}).get(i,x))for i,(h,x) in enumerate(list(tglist(n))[:count],1)if i not in skip]
 G(n,'F',z+list(extra),**kw)

