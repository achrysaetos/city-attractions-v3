from finish import *
import itertools
def append(c,folder,contents):
 p=Path(f'edits/{c}.{folder}')
 existing=manual(c,folder)
 data=[l for l in contents if l not in existing and l]
 if data:
  with p.open('a') as f:f.write('\n'.join(data)+'\n')
def xxpair(c,D=None,minv=75,lim=525):
 D=D or all_rows(c); L={}
 for a in candidates(c,D)[:lim]:
  if a.get('ta') and 't'+str(a['ta']) in D:
   b=D['t'+str(a['ta'])]
   if b['v']<minv or b.get('closed'): continue
   if b['key'] in a['evidence']:continue
   n1=norm(a['name']);n2=norm(b['name'])
   sm=max(fuzz.ratio(n1,n2),fuzz.token_set_ratio(label(a['name']),label(b['name'])))
   di=cmp(a,b)[0]
   L.setdefault(b['key'],[]).append((a,b,sm,di))
 return L
def xinfo(c,act=False):
 lines=[]
 for combos in xxpair(c).values():
  for a,b,sm,di in combos:
   good=len(combos)==1 and (di<=130 and sm>=62 or di<=350 and sm>=92)
   if good:lines.append(a['key']+' '+b['key'])
   if not good:print(a['key'],b['key'],int(di),int(sm),a['name'][:31],b['name'][:27])
 if act:append(c,'merge',lines)
 print('pairs (eligible)',len(lines))
ruleal=r'^((Capsule |Resort |Spa |Business |Japanese-style business |Extended stay |Hot spring )?(Hotel|Guest house|Hostel|Lodging|Love hotel|Inn|Youth hostel|Serviced apartment|Motel|Holiday apartment|Bed & breakfast|Vacation home rental agency|Japanese inn|Hostal|Guesthouse|Homestay|Ryokan)|Rent(al)? agency|real estate|bank|insurance|car rental|mobile phone repair|car dealer|medical center|dental clinic|pharmacy|orthopedic|chiropractor|gym|beauty salon|hair salon|fitness center|optometrist|university hospital|dentist|hospital|skin care clinic|doctor|apartment building|apartment complex|law firm|barber shop|tattoo shop|pharmacy|veterinarian|property management company|language school|repair service|currency exchange service)( |$)'
rgxpoints=r'tours?|tourist agency|sightseeing agency|taxi service|transit station|railroad station|train station|subway station|transit stop|airport|bus stop|parking|terminal|travel agency|transport service|bus station|ferry service|international airport|public transportation|bridge toll|tour agency'
def primary(a):return ((a.get('cat') or [''])[0] or '').strip()
def reject(c,act=False):
 d=all_rows(c);cats=[];other=[];audit=[]
 for a in candidates(c,d,no_loc=True)[:600]:
  typ=primary(a)
  if re.search(ruleal,typ,re.I):
   cats.append(a['key'])
   if a['key'][0]=='w' and re.search('restaurant|tourist attraction|shopping mall|spa|observation deck',str(a.get('cat')),re.I):audit.append(a['name'])
  elif re.search(rgxpoints,typ,re.I) or re.search('(?:\\b|_)(?:tour|tours|touring|airport|hotel|guest house)\\b',a['name'],re.I):
   other.append(a['key']+' '+a['name'][:40])
 print(c,'omit',len(cats), 'lodging check',audit[:8])
 print(' '.join(other))
 if act:append(c,'exclude',[' '.join(cats)+'|Lodging and general services'] if cats else [])
def alist(c,act=False):
 d=all_rows(c)
 rr=candidates(c,d,no_loc=True)
 for a in rr[:455]:
  if a['key'][0]!='t':continue
  opts=[]
  for b in rr[:670]:
   if b['key'][0] not in 'wd':continue
   di,sm=cmp(a,b)
   if di>300 and sm<75:continue
   sm2=fuzz.ratio(norm(a['name']),norm(b['name']))
   adj=sm*.5+sm2*.5-(min(di,400)/14 if a['lat'] else 12)
   opts.append((int(adj),int(di),b['key'],b['name'][:25]))
  opts.sort(reverse=True)
  if not a['lat'] or (opts and opts[0][0]>32):print(a['key'],a['name'][:25],('NO' if not a['lat'] else ''),'|',' '.join(str(x) for x in opts[0]) if opts else '-')
def chain(c,pats):
 d=all_rows(c);lines=[]
 for pat in pats.strip().splitlines():
  members=[x for x in candidates(c,d,no_loc=True) if re.search(pat,x['name'],re.I)]
  if len(members)<=1:continue
  print(pat[:18],'/'.join(x['key']+' '+x['name'][:19] for x in members)[:250]);lines.append(' '.join(x['key'] for x in members))
 append(c,'chains',lines)
def quick(c,first=1,last=400):
 for i,a in enumerate(candidates(c,all_rows(c)),1):
  if first<=i<=last:print(a['key'],a['name'][:55])
def cases(c,cut=300):
 rr=candidates(c,all_rows(c));print(c,len(rr),len(get_guide(c)),rr[cut-1]['base'],min(a['v'] for a in rr[:cut]))
 print(' '.join(f"{k}: {n}" for k,n in Counter(primary(a)[:23]for a in rr[:cut]).most_common(18)))
if __name__=='__main__':
 c=sys.argv[1]
 for act in sys.argv[2:]:
  if ':' in act:
   quick(c,*[int(j) for j in act.split(':')]);continue
  {'x':xinfo,'z':reject,'a':alist,'count':cases}[act.strip('+')](c,**({'act':True} if '+' in act else {}))
