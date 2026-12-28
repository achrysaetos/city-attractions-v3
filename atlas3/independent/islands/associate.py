from pool import *
def associations(city,dist=130,s=0,n=120,mode=1,gs='ASRFE',minv=15,alias=0,cand=0):
 arr=Q(city).arr if cand else load(city)[0];grid=defaultdict(list); out=[]
 for a in sorted(arr,key=lambda a:-a['v']):
  if a['lat'] is None or a['v']<minv:continue
  x=int(a['lon']*105000/dist);y=int(a['lat']*110000/dist)
  for dx in (-1,0,1):
   for dy in (-1,0,1):
    for b in grid[(x+dx,y+dy)]:
     if b['g']not in gs:continue
     d=round(math.hypot((a['lat']-b['lat'])*110000,(a['lon']-b['lon'])*105000))
     if d>dist:continue
     ao=[o for o in a['obs'] if o['platform'] not in {p['platform']for p in b['obs']}]
     if not ao:continue
     joined=b['obs']+ao
     agree=evaluate(city,b['g'],joined)
     reason='pass' if agree['band']and not b['band']else 'loss' if b['band']and not agree['band']else'na'
     if mode==1 and reason=='na':continue
     if mode==2 and reason!='loss':continue
     if mode==3 and reason!='pass':continue
     if mode==4 and reason!='na':continue
     def token(a):return set(re.findall('[a-z]+',' '.join([a['name'],*a['alt']]).lower()))-set('a an and for at stall shop restaurant coffee bar bakery market singapore village park street road district mall place hotel area centre center singaporean chinese malay japanese food foodcourt the building tourist gardens garden harbour sentosa bay city'.split())
     both=token(a)&token(b)
     if alias==1 and not both:continue
     if alias==2 and both:continue
     out.append((not bool(both),d,b['key'],b['g'],b['name'][:34],b['r'],b['v'],a['key'],a['name'][:32],a['r'],a['v'],reason+str(round(agree['q'],3))))
  grid[(x,y)].append(a)
 print('count:',len(out))
 for row in sorted(out)[s:s+n]:print(*row[1:])
if __name__=='__main__':exec(sys.argv[1])
