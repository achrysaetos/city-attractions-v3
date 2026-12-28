from top import *
def data(c):
 materials={};pd={}
 for p in sorted(list(L.glob(c+'*.json'))+list(D.glob(c+'*.json'))):
  d=read(p)
  if not d.get('rows'):continue
  for t in d['rows']:
   if not t.get('r')or not t.get('v'):continue
   y=dict(t,city=c,catpage=d['source'],date=d['accessed'][:10],page=p.name,recent=True);idx=t['id']
   materials.setdefault(idx,y)
 for p in sorted(Path('../atlas2/raw/top',c).glob('*.json')):
  if c=='tw'and not p.name.startswith('taipei_'):continue
  d=read(p)
  for t in d.get('rows')or[]:
   if t.get('r')and t.get('v'):materials.setdefault(t['id'],dict(t,city=c,catpage=d['source'],date=d['accessed'][:10],page=p.name,recent=False))
 return materials
def skipcat(s):
 return bool(re.search(r'clinic|hospital|doctor|medical|dental|dentist|accommodation|guest house|hotel|hostel|train station|bus (?:station|stop)|subway station|airport|university|lodging|bank|hair salon|salon|gynecologist|piercing service|optician|real estate|nail |care center|pilates|fitness center|wellness center|skin care|facial spa|pharmacy|hairdresser|training centre|course|repair|photography service|beautician|convenience store|gas station|financial|compound|lounge|immigration|apartment|sports complex|pharmacy|software|wedding venue|photo studio|massage therapist|florist|supplier|manufacturer|supermarket|fast food|car rental|airport lounge|agency|wedding service|business center|car dealer|personal trainer|mall kiosk|convenience store|money transfer|fitness|superstore|real estate|guard|electronics repair shop|barber|gy[m]|cosmetic|chiropractor|veterinarian|massage parlor|medical spa|office supply|cleaning|pawn shop|residential|inn$|bank|home improvement|auto parts|grocery store|paper store|coach|locksmith|supplier|bicycle repair|luggage storage|plastic surgeon|office |appliance store|garage|mechanic|tattoo|furniture store|self-storage|mental health|consultant|convention center|house cleaning|property|software|insurance|travel agency|passport|office building|sporting goods|parking|athletic field|phone repair|fabrication',s,re.I))
def category(o):
 t=str(o.get('category')or'')
 return types([dict(name=o['name'],cat=[t],v=o['v'],key='d'+str(o['id']))])
def directory_candidates(c):
 seen=read(root/'archive'/f'{c}.json')['records']
 ids={x['key']for x in seen}
 pids={x['placeid'] for x in seen if x.get('placeid')and x.get('lat')}
 titles={norm(x['name']):x['key']for x in seen}
 out={}
 for idx,z in data(c).items():
  k='d'+str(idx)
  if k in ids or z['placeId']in pids:continue
  g=category(z);name=z['name'];t=z['category']
  if z['v']<90 or z['r']<4.04:continue
  if skipcat(t) or re.search(r'7.eleven|sukiya|UNIQLO|McDonald|Burger King|pizza hut|don don donki|starbucks|JINS\\b|kentucky fried|familymart|barbershop|kfc |hotel \\w+ by|two men bagel|anytime fitness|dental|tully.s coffee|early childhood|holiday inn|marriott|quicksilver|Bic Camera|wendy.s|daiso |joyful family|Doutor |lawson\\b|tokyo milk cheese|Walmart|Yoshinoya|duty free|hostel|tsutaya (?!books)|RINGRAM|[Ee][Yy][Ee] [Cc]linic|station$",',name,re.I):continue
  if (g not in CODES):continue
  dummy=dict(v=z['v'],r=z['r'],key=k)
  matches=[m for m in CODES if evaluate(c,m,[dummy])['band']]
  if not matches:continue
  priority=0
  if g in 'ARE':priority+=3
  if not z.get('recent'):priority-=1
  if z['v']<200:priority-=1
  if g=='F'and not z.get('recent'):priority-=2
  if g=='F'and not('F'in matches or 'market'in name.lower()):continue
  if g in 'SE'and g not in matches and 'R'not in matches and not re.search('street|market|arcade|alley|square|avenue|town|district|island|waterfront|quarter|business park',name+' '+t,re.I):continue
  if norm(name)in titles:priority-=1
  if re.search('museum|temple|department store|stationery|book store|scenic spot|tea store|craft store|traditional market|art gallery|anime|antique|gift shop|cinema|market|entertainment|theater|hobby|toy store|general store|cutlery|craft|pottery|fashion|store|mall|workshop|shrine|garden|historic landmark|river|viewpoint|ruins|promenade|library|scenic|arcade|historic walking|performing|live music|jazz|scenic spot|amusement|observatory|park|traditional|kimono|pottery|sweets|public bath|science|zoo|theatre|exhibition|theater|landmark|park|vinyl|cultural',t+' '+name,re.I):priority+=3
  if re.search('wedding|shisha|gold shop|skin |massage|private driver|exchange|jewelry|pilates|bookoff |ring |laundry|rings|karaoke |disco club|diamond|rental|luxury resale|bank|tennis|nail salon|hair |repair|sauna|barber|hypermarket|beauty|fast food|electronics store',name+' '+t,re.I):priority-=4
  if c in cn:priority+=1
  if c in ['ky','os','sz']:priority+=1
  if g=='F'and 'F' in matches and re.search('tea house|brew|historic|Michelin|hawker|local special|tavern|tea shop|confectionery|patisserie',t+' '+name,re.I):priority+=3
  out[k]=dict(z,kind=g,passes=''.join(matches),priority=priority,similar=titles.get(norm(name),''))
 return out
def report():
 out={}
 for c in names:
  a=directory_candidates(c)
  order=sorted(a,key=lambda k:(-a[k]['priority'],-a[k]['v'],k))
  out[c]=[a[k]for k in order]
  print(c,len(a),Counter(t['kind']for t in a.values()),Counter(t['priority']for t in a.values()),flush=True)
  (root/'checks'/f'{c}.directory.txt').write_text('\n'.join(f"{a[k]['priority']:2} {k} {a[k]['kind']}{a[k]['passes']} {a[k]['r']}/{a[k]['v']} {a[k]['name']} [{a[k]['category']}] {a[k]['similar']}"for k in order))
 write('checks/queue.json',out)
if __name__=='__main__':report()
