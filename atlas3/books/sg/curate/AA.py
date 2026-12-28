
def _num(n,path='//h2|//h3|//h4',namesOnly=False,tail=r'\s+[–—]\s+',prefix=r'^\s*#?\d(?:\s*\d)?\s*[\.\)]\s*'):
 d=article(n);body=string(d)
 heads=[string(h)for h in d.xpath(path) if re.match(prefix,string(h))]
 points=[];offset=0
 for h in heads:
  x=body.rfind(h,offset)
  assert x>=0,(n,h)
  points.append(x)
  offset=x+len(h)
 for j,h in enumerate(heads):
  nm=re.split(tail,re.sub(prefix,'',h),1)[0].strip(' :')
  details=body[points[j]+len(h):points[j+1] if j+1<len(points)else len(body)]
  yield nm,details
def _near(n,nm,s,c=''):
 adr=''
 s=s.split('Singapore Office (HQ)')[0].replace('Address Contact Info Address','Address:').replace('Contact Info Address','Address:').split('Upcoming Events')[0]
 if c:
  m=re.search(r'(?i)(?:unit|stall|shop)(?: (?:number|no\.?))?\s*:?\s*#?(B?\d{1,3}[-–]\d{1,4}[ABC]?(?:\s*[/&]\s*#?(?:\d{1,3}[-–])?\d+[ABC]?)?)',s)
  if not m:m=re.search(r'#(B?\d{1,3}[-–]\d{1,4}[ABC]?)',s)
  adr=c+(' #'+m[1]if m else '')
 else:
  m=re.search(r'(?i)(?:Full |Outlet |Original )?[Aa]ddress:?\s*([^.|!?]{1,123}?\b\d{6}\b)',s)
  if m:adr=m[1]
  else:
   ex=re.findall(r'(?:(?:'+re.escape(nm)+r')\s*[,–]\s*|Address: ?|(?:\.\s+)(?=(?:#\d|\d+[A-Z]? [A-Z])))([^!.?]{4,123}?\b\d{6}\b)',s,re.I)
   if ex:adr=ex[0]
   else:
    m=re.search(r'(?i)(?:\b(?:Location|Address|Venue):\s*)?((?:#\d\d-[\dA-Za-z–/]+\s*[:,]?\s*|[0-9]{1,4}[A-Z]? [A-Za-z]{2})[^!.?]{1,80},\s*(?:S(?:ingapore)? )?\d{6}\b)',s)
    if m:adr=m[1]
    elif re.search('multiple (?:outlets|locations|stores)|various outlets',s,re.I):adr='Several branches'
  if adr.lower().startswith((nm.lower()+',',nm.lower()+' ,')):adr=adr[len(nm)+1:].strip()
  adr=re.sub(r'^(?:(?:available|shop) online and at |available for delivery and dine-in at )','',adr.strip(',: '))
  if re.search('2027|2026|daily|opening hours|credit|reviews|\\$|pickup|features| includes | their |see also| you | they ',adr,re.I):adr=''
 return adr
def sgseq(n,c='',**kw):return [(name,_near(n,name,s,c)) for name,s in _num(n,**kw)]
def HS(n,types='F',c='',drop='',changes=None,addresses=None,extra=None,addtypes='',args=None,**kwargs):
 m=[];cl=''
 removals={int(i)for i in ids(str(drop))}
 rows=sgseq(n,c,**(args or {}))
 if isinstance(types,str):types=types.replace(' ','')
 for j,(name,a) in enumerate(rows,1):
  if j in removals:continue
  nm=(changes or {}).get(j,name)
  loc=(addresses or {}).get(j,a)
  k=types.get(j,types.get(0)) if isinstance(types,dict) else types if len(types)==1 else types[j-1]
  assert k,(n,j,name)
  m.append((nm,loc));cl+=k
 if not ('take'in kwargs):
  kwargs['take']='Numbered destinations' if not drop else 'Selected numbered destinations'
  if c:kwargs['take']+=' within '+c
 G(n,cl,m,add=extra or [],addtypes=addtypes,**kwargs)
def scan(nums,size=22,addresses=False,**kw):
 for i in idlist(nums):
  z=sgseq(i,**kw)
  print(i,len(z),sum(bool(ad)for nm,ad in z),'|'.join(str(j)+nm[:size]+(':'+ad[:26]if addresses else '')for j,(nm,ad) in enumerate(z,1)))

