from public import *
from log_discovery import *
def smart(url):
 try:
  r,t,d=get(url)
  if t is None:return dict(url=url,status=r.status_code)
  b=norm(' '.join(t.xpath('//body//text()[not(ancestor::script or ancestor::style)]')))
  u=str(r.url);title=' '.join(t.xpath('//title/text()'))
  meta=t.xpath('//meta[@name="description"]/@content')
  anchor="Editor's Description"
  desc=b.split(anchor,1)[1].split(' Map',1)[0][:570] if anchor in b else ''
  if len(desc)<30 and meta:desc=meta[0][:460]
  before=b.split(anchor)[0]
  terms=[q[0] for q in re.finditer(r'[Hh]as closed|closed permanently|permanently closed|temporarily closed|haven.t updated this listing|no longer open|Last reviewed: [A-Za-z]{3,8} \d{1,2}, 20\d\d',before)]
  lnks=list(dict.fromkeys((urljoin(u,a.get('href')),norm(' '.join(a.itertext()))[:72])for a in t.xpath('//a[@href]') if re.search('/(?:event/|events/|articles/)',a.get('href')) and not re.search('ads/|/add',a.get('href'))))[:14]
  return dict(url=u,status=r.status_code,title=title,terms=terms,meta=(meta or [''])[0][:260],desc=desc,links=lnks,date=today())
 except Exception as e:return dict(url=url,status=str(e))
def visit(keys):
 p=Path('desk/sh-smart-venues.json')
 j=json.loads(p.read_text())if p.exists()else {}
 urls=dict(metadata('sh'));errs=0
 for k in keys:
  if k in j:continue
  u=next((u for u in urls if '/venue/'+k+'/' in u),None)
  if not u:print('unknown',k);continue
  r=smart(u);print(k,r.get('title',r.get('status')),','.join(r.get('terms',[])),flush=True)
  if r.get('status') in (403,429):break
  if r.get('status') != 503:
   j[k]=r;p.write_text(json.dumps(j,ensure_ascii=False))
  errs=errs+1 if r.get('status')==503 else 0
  if errs>=3:break
  time.sleep(2)
def read(keys):
 j=json.load(open('desk/sh-smart-venues.json'))
 for k,v in j.items():
  if not keys or k in keys:
    print(k,v.get('title','')[:38],','.join(v.get('terms',[]))[:27],(v.get('desc') or v.get('meta',''))[:340])
if __name__=='__main__':
 keys=sys.argv[2:]
 if sys.argv[1]=='visit':visit(keys)
 else:read(keys)
