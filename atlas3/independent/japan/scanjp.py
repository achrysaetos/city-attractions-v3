from cache import *
pattern=re.compile(sys.argv[1],re.I)
found=0
for path,meta in records():
 if meta.get('status')!=200:continue
 try:
  z=next(pub.glob(path.stem+'*.html.gz'))
  raw=gzip.decompress(z.read_bytes()).decode('utf-8',errors='ignore')
  if not pattern.search(raw):continue
  tree=fromstring(re.sub(r'<[?]xml[^>]*[?]>', '', raw))
  for x in tree.xpath('//script|//style|//noscript'):x.drop_tree()
  s=' '.join(tree.text_content().split())
  m=pattern.search(s)
  if m:print(path.stem[:6],meta['url'][:63],s[max(0,m.start()-30):m.end()+42][:100]);found+=1
 except Exception:continue
print('matches',found)
