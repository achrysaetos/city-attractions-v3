from log_discovery import *
from urllib.parse import urldefrag
def smartcredits(rows):
 j=json.load(open('desk/sh-smart-venues.json'));d=json.load(open('desk/sh-dining.json'));f=json.load(open('desk/sh-signals.json'))
 for l in rows.splitlines():
  if not l.strip():continue
  ref,cat,name,detail,k=l.split('|')
  if ref in j: row=j[ref]
  elif ref in f: row=f[ref]
  else:
   rs=[z for u,z in d.items()if ref in u]
   if len(rs)!=1:print('Ambiguous',ref,[z['url']for z in rs]);continue
   row=rs[0]
  if row.get('status')!=200:print('missing',ref);continue
  append('sh','|'.join([cat,name,row['url'],detail,k]),row['date'])
if __name__=='__main__':smartcredits(sys.stdin.read())
