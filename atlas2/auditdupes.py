from assist import *
from urllib.parse import urlsplit
def auditmerge(c,verbose=False):
 d=all_rows(c)
 group,exc,ch=decisions(c)
 for k,g in group.items():
  if k==g or k not in d or g not in d or (k.startswith('c') or g.startswith('c')):continue
  a,b=d[g],d[k]
  di,sm=cmp(a,b)
  t=fuzz.ratio(norm(a['name']),norm(b['name']))
  if verbose or (di>210 or t<65 or sm<73):
   print(g,k,int(di),int(t),a['name'][:25],'|',b['name'][:26])
def auditpair(c,n=305):
 d=all_rows(c)
 seen=set()
 rr=candidates(c,d)
 for a in rr[:n]:
  for b in rr[:n+55]:
   if a==b: continue
   k=tuple(sorted([a['key'],b['key']]))
   if k in seen:continue
   samepid=a.get('placeid') and a.get('placeid')==b.get('placeid')
   ha=urlsplit(a.get('website') or '').hostname
   hb=urlsplit(b.get('website') or '').hostname
   same=ha and hb and ha==hb and not re.search('tabelog|facebook|google|top-rated|instagram|webpage|hotpepper|tiktok|gnavi|twitter|eventsearch|yahoo|lit.link|youtube|owst|linktr|tablecheck|line.me|openrice',ha,re.I)
   if not (same or samepid) and (abs(a['lat']-b['lat'])>.0019 or abs(a['lon']-b['lon'])>.0024):continue
   di,sm=cmp(a,b)
   if samepid or same or (di<5 and sm>35 or di<80 and sm>=56 or di<160 and sm>=73):
    print(a['key'],b['key'],int(di),int(sm),a['name'][:21],'|',b['name'][:21],'PID' if samepid else ha if same else '')
    seen.add(k)
if __name__=='__main__':
 for c in sys.argv[1:]:
  print(c)
  if c[0]=='-':auditmerge(c[1:])
  else:auditpair(c)
