from intelligence import *
from functools import lru_cache
docmap=lru_cache(maxsize=None)(docmap)
def source(c,k):
 d=docmap(c);u=d.get(k,k)
 if not u.startswith('http') or 'imenu.com' in u:return ''
 m,b=fetch(u)
 if m.get('code')!=200:return ''
 tr=tree(b)
 if k[0]=='m' and k[1:].isnumeric():
  data=tr.xpath('//div[contains(@class,"data-sheet__description")]')
  if data:return clean(data[0].text_content())
 return textbody(tr)
def search(c,words):
 d=docmap(c);seen=set();lim=int(os.getenv('N',6));cs=Counter()
 for k,u in d.items():
  if u in seen or 'imenu.com' in u:continue
  seen.add(u)
  if not all((re.search(os.getenv('FILT','.'),k),not re.search(os.getenv('EXCL','^xwhat'),u))):continue
  s=source(c,k)
  for w in words:
   if cs[w]>=lim:continue
   m=re.search(w,s,re.I)
   if not m:continue
   print(w,k,s[max(0,m.start()-25):m.end()+int(os.getenv('L',72))]);cs[w]+=1
  if len(cs)==len(words) and min(cs.values())>=lim:return
if __name__=='__main__':
 c,*args=sys.argv[1:]
 if args[0]=='?':search(c,args[1:])
 else:
  for k in args:
   print(k,source(c,k)[int(os.getenv('O',0)):int(os.getenv('L',270))])
