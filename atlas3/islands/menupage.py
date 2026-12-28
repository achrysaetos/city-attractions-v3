"""Read public restaurant menus embedded as images with offline OCR for identity and dish checks."""
from intelligence import *
import subprocess
def menu(c,key,index):
 d=docmap(c);u=d[key];m,b=fetch(u);assert m['code']==200 and b
 idx=tree(b).xpath('//img')[int(index)]
 url=urljoin(m.get('final',u),idx.get('src')); assert 'menu' in u.lower() or 'canteen'in u.lower()
 assert url.startswith('https://') and re.search(r'[.](jpe?g|png)([?]|$)',url,re.I)
 print(key,url,flush=True)
 u,meta,path=paths(url)
 if not meta.exists():
  time.sleep(1.3)
  try:
   with urlopen(Request(u,headers={'Accept':'image/jpeg,image/png','User-Agent':'AtlasVisitorGuideResearch/1.0'}),timeout=18) as response:
    fmt=response.headers.get('Content-Type')
    if fmt.split(';')[0] not in ('image/jpeg','image/png'):return print('Not a menu image',fmt)
    b=response.read(6500000)
    if len(b)==6500000:return print('Large file skipped')
    record=dict(url=u,date=datetime.now(timezone.utc).strftime('%Y-%m-%d'),code=response.status,final=response.url,content_type=fmt,length=len(b))
    path.write_bytes(gzip.compress(b));meta.write_text(json.dumps(record))
  except Exception as exc:return print(str(exc)[:110])
 me,b=fetch(u)
 if not b:return
 rr=subprocess.run(['tesseract','stdin','stdout','--psm','6'],capture_output=True,input=b,timeout=30)
 print(rr.stdout.decode('utf-8','replace')[:2200].strip())
if __name__=='__main__':
 c,*keys=sys.argv[1:]
 for item in keys:menu(c,*item.split(':'))
