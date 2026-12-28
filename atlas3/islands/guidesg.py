from clusterf import *
import unicodedata
def norm(s):return re.sub('[^a-z0-9 ]','',unicodedata.normalize('NFKD',s).lower()).replace(' ','')
def key(n):
 a=re.split(' @| [|–:-] | / | , |#|[（(]',n)[0]
 a=re.split(' (?:by [A-Z]|Restaurant|Cafe|Bistro|Singapore)',a.strip())[0]
 return norm(a)
def documents():
 out={}
 for k,u in getdocs().items():
  if not re.match('^https://(?:thehoneycombers.com/singapore/|eatbook.sg/|sethlui.com/|thesmartlocal.com/)',u) or '?s='in u or not re.search('_[0-9]+',k):continue
  s=guide(k)
  if len(s)>2000:out[k]=norm(s)
 return out
if __name__=='__main__':
 ds=read();e=documents();res={}
 for k,d in ds.items():
  n=key(d['name'])
  if len(n)<5:continue
  matches=[v for v,s in e.items() if n in s]
  if matches:res[k]=[d['name'][:34],matches]
 savetab('sg.guidememo.tsv',[[k,n,' '.join(mm)]for k,(n,mm) in sorted(res.items(),key=lambda p:p[1][0])])
 print(len(ds),len(e),len(res))
