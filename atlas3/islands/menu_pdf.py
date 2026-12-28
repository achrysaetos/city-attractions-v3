"""Take factual notes from first-party linked restaurant menus available without a login."""
from intelligence import *
import subprocess
def pdf_menu(c,key,index):
 u=docmap(c)[key];m,b=fetch(u);assert m['code']==200 and b
 l,v=links(u)[int(index)]
 assert v.startswith('https://') and re.search('([.]pdf($|[?])|/menu/beverage$)',v,re.I) and re.search('lunch|menu|carte|drink|food|chef|dish|halal',l+' '+v,re.I)
 print(key,l[:27],v,flush=True)
 v,meta,path=paths(v)
 if not meta.exists():
  time.sleep(1.2)
  try:
   with urlopen(Request(v,headers={'Accept':'application/pdf','User-Agent':'AtlasVisitorGuideResearch/1.0'}),timeout=18) as response:
    fmt=response.headers.get('Content-Type')
    if fmt.split(';')[0] not in ('application/pdf','application/octet-stream'):return print('Skip',fmt)
    b=response.read(7800000)
    if len(b)==7800000 or not b.startswith(b'%PDF'):return print('Large or non-PDF file skipped')
    record=dict(url=v,date=datetime.now(timezone.utc).strftime('%Y-%m-%d'),code=response.status,final=response.url,content_type=fmt,length=len(b))
    path.write_bytes(gzip.compress(b));meta.write_text(json.dumps(record))
  except Exception as exc:return print(str(exc)[:110])
 me,b=fetch(v)
 if not b:return
 rr=subprocess.run(['pdftotext','-layout','-','-'],capture_output=True,input=b,timeout=22)
 print(' '.join(rr.stdout.decode('utf-8','replace').split())[:3100])
if __name__=='__main__':
 c,*keys=sys.argv[1:]
 for item in keys:pdf_menu(c,*item.split(':'))
