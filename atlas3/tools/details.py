from opportunities import *
# No general services. Only nominated and eligible records or strong counterevidence tied to existing IDs.
non=rx(r'買取|バイセル|おたからや|なんぼや|kaitori|hichifukujin|otakaraya|best life|besutoraifu|nanboya|daikokuya|kishu|I-PRIMO|wedding|drug store|jewelry buyer|貴金属|pharmacy|recycle|warehouse club|hypermarket|pawn|desktop repair|second hand dealer|mobile phone|outlet store|diamond|jewelry store|Cosmetics|gems|HIS Kansai|climbing gym|sports club|football pitch|children.*playground|sauna|laser|night club|karaoke|otakara|internet cafe|sleep lab|aroma oil|printing|watch repair|gift card store|tour agency|Pilates|massage|商会大厦|asian grocery|import company|pet shop|bus station|pilates|transportation|hookah|shisha|eyesight|optic|clínic|car rental|fix |darts |copy shop|football club|video game rental|candy shop|sporting goods|trading card|kebab shop|darts bar|manufactur|computer support|fitness|golf club|pawnshop|residence|medical|cosmetics|eyebrow|spa and health club|bedding|dental|billiards|bike shop|car service|bridal|children.s clothing|accommodation|Coin LUCK|milk tea shop|cigar shop|shave|Currency Exchange|game center|shuttle bus|swimming pool|rental service|fishing equipment|security|taxi|washing|tuning|Telecommunications')
featured=rx(r'cutlery|souvenir|anime|vintage|stationery|local history|amusement park|aquarium|observation deck|scenic|specialty|jazz|cultural |playhouse|jewellery workshop|craft|market|art supply|glänta|akanece|it[ōo]aware|silversmith|book|library|scenic|temple|waterfront|theme park|theatre|exhibit|festival|performing art|concert hall|dinner theatre|Live Music|national|confection|electronics store|artisan|barbecue stand|department store|washi|ferry|arcade|tatami|origami|tea store|cultural center|village|castle|museum|traditional|Chinese Printing|boutique|japanese sweets|gallery|historical|shrine|religious|buddhist|handicrafts|tourist attraction|cooking|bonsai|calligraphy|observation|knowledge|arts centre|public bath|sumo|music venue|spa town')
def priority(c,a):
 n=a['name']+' '+a['category'];g=a['kind']
 if non.search(n)and not featured.search(n):return -1
 if g=='F'and a['priority']<0 and not featured.search(n)and not a['similar']:return -1
 if g=='R'and g not in a['passes']and not(a['similar']or re.search(r'market|district|village|town|shopping street',n,re.I)):return -1
 if g=='S'and g not in a['passes']and not (featured.search(n)or a['similar']or 'A'in a['passes']and 'business park'in n.lower()):return -1
 if g=='E'and g not in a['passes']and not featured.search(n):return -1
 w=max(a['priority']+2,0)+int(bool(a['similar']))+4*int(bool(featured.search(n)))+int(c in cn)+int(g=='A')+int(a['recent'])
 if c in cn+['ky','os']:w+=2
 if c=='ty':w-=1
 return w
def getlist(deep=False):
 qs=read('checks/queue.json');jobs=[]
 for c,arr in qs.items():
  for t in arr:
   pri=priority(c,t)
   if pri>=0 and (deep or pri>=3):
    jobs.append((pri,c,t))
 # Missing contrary or supporting stars for an exact title with no Google record always merits identity review.
  orig=read('screen/'+c+'.json');raw=read('archive/'+c+'.json')['records']
  known={z['placeid']for z in raw if z.get('placeid')}
  knownids={int(z['key'][1:])for z in raw if z['key'][0]=='d'}
  atitles={norm(tt):x for x in orig if x['v']>=100 and not any(i['platform']=='g'for i in x['obs']) for tt in x['alt'] if len(norm(tt))>=4}
  for t in data(c).values():
   if t['id']in knownids or t['placeId'] in known or t['v']<100 or skipcat(t['category'])or non.search(t['name']):continue
   x=atitles.get(norm(t['name']))
   if not x:continue
   if x['g']=='X' or not(x['band']or x['r']>=4.1 or t['r']>=4.1):continue
   jobs.append((12,c,dict(t,kind=x['g'],similar=x['key'],tag='check')))
 out=[];seen=set()
 for pri,c,t in sorted(jobs,key=lambda g:(-g[0],-g[2]['v'],g[1])):
  if t['id']in seen:continue
  seen.add(t['id']);out.append({**t,'weight':pri})
 return out
def show(deep=False):
 out=getlist(deep)
 print(len(out),Counter(x['city']for x in out),Counter(x['kind']for x in out),flush=True)
 print(Counter(t.get('tag')for t in out),flush=True)
 write('checks/jobs.json',out)
 return out
def main():
 q=read('checks/jobs.json') if '--reuse' in sys.argv else show('--deep' in sys.argv)
 if '--fetch'not in sys.argv:return
 f=Client(5.2)
 for t in q:
  k=str(t['id']);path=Path('raw/place')/(t['city']+'_'+k+'.json')
  if path.exists():continue
  prior=Path('../atlas2/raw/top')/t['city']/'poi'/(k+'.json')
  if prior.exists():
   p=read(prior)
   if p.get('record',{}).get('latitude'):
    write(path,p);continue
  u=t['url']
  if not u.startswith(base+'/'):continue
  obj=f.get(u,path,detail)
  if f.blocks:return
  if not obj.get('record'):print('missing',t['city'],t['name'],flush=True)
  else:print(t['city'],t['name'][:38],obj['record'].get('r'),obj['record'].get('printed'),flush=True)
if __name__=='__main__':main()
