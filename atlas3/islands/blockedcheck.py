from public import *
import collections
failed=collections.Counter({"okchickenrice.com":1,"www.srivkt.org":1,"lkcnhm.nus.edu.sg":1,"museum.nus.edu.sg":1,"nus.edu.sg":1})
for p in cache.rglob('*.json'):
 try:m=json.loads(p.read_text())
 except ValueError:continue
 if m.get('code') in (401,403,429) or '403' in m.get('error',''):failed[urlsplit(m['url']).netloc]+=1
for f in sys.argv[1:]:
 for l in open(f):
  u=l.strip();h=urlsplit(u).netloc
  if h in failed:print(f,h,failed[h])
