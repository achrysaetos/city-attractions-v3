from catalog import *
@lru_cache
def idx():
 reg=history()
 order={r[1]:str(i+1) for i,r in enumerate(reg)} # each url requested once
 return {order[p]:v for p,v in registry().items()}
def nr(k):
 return next(i for i,v in idx().items() if v[1]==k)
def article(n):
 return read(idx()[str(n)][1])
def idlist(seq='',pub=''):
 if type(seq)==int:seq=str(seq)
 for i in ids(seq) if seq else idx().keys():
  if i in idx() and (not pub or idx()[i][2]in pub.split()):yield i
def listing(seq='',pub='',width=47,topic='.'):
 for i in idlist(seq,pub):
  t,k,p,u,s,_,title,n=idx()[i]
  if re.search(topic,title,re.I):print(i,p,title[:width])
def inspect(s,pub='',expr='//h1|//h2|//h3|//h4|//h5',chapter=25,entries=12,offset=0,verbose=False):
 for i in idlist(s,pub):
  t,k,p,u,a,_,name,n=idx()[i];d=read(k)
  z=[tag for tag in d.xpath(expr)if string(tag)]
  print(i,p,len(z),name[:34],' / '.join(((tag.tag+'.'+str(tag.get('class','')[:22])+':'if verbose else '')+string(tag)[:chapter])for tag in z[offset:offset+entries]))
def structure(s,pattern='.',selector='//h1|//h2|//h3|//h4|//h5|//p|//strong|//b|//a',limit=8,per=62):
 for i in idlist(s):
  d=article(i);z=d.xpath(selector)
  print(i,idx()[i][6][:35])
  n=0
  for a in z:
   if (v:=string(a))and re.search(pattern,v,re.I):
    print(' '.join(el.tag+('#'+el.get('id')[:12]if el.get('id')else '')+('.'+el.get('class').strip()[:27]if el.get('class')else '') for el in list(a.iterancestors())[:4][::-1]+[a]if type(el.tag)is str),v[:per])
    n+=1
   if n>=limit:break
def body(i,path='',a=0,b=900):
 doc=article(i)
 if path:doc=doc.xpath(path)[0]
 s=string(doc)
 print(i,len(s),s[a:b])
def parents(i,needle):
 for z in article(i).xpath('//*'):
  if type(z.tag)!=str or not z.text or not re.search(needle,z.text,re.I):continue
  print(z.text[:55])
  print([(a.tag,a.get('class','')[:52],a.get('id',''),len(string(a)))for a in [z]+list(z.iterancestors())[:9]])
  break
def meta(n):
 z=article(n)
 print(n,[(v.get('name') or v.get('property'),v.get('content')[:40]) for v in z.xpath('//meta[@content]')if re.search('uthor|time|ate|publish|lang|local|editor',(v.get('name') or v.get('property') or ''),re.I)],[(v.get('datetime'),string(v)[:18])for v in z.xpath('//time')][:4])

