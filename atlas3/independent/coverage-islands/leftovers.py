from library import *
def known(c):
 ids={x['key']for x in rows[c]}|set(aliases(c))
 placeids={x['placeid']for x in rows[c] if x.get('placeid')}
 for a in rows[c]:
  for x in a['obs']:
   if x.get('placeid'):placeids.add(x['placeid'])
 return ids,placeids
def gather(c):
 d={} 
 for group,name,source in [('top',f'../atlas2/raw/top/{c}','d'),('new','raw/directory','d'),('ward','raw/ward','w'),('older',f'../atlas2/raw/wl/{c}','w'),('hood','raw/neighborhood','w')]:
  files=list((root/name).glob(('*'if group in ('top','older')else c+'*')+'.json'))
  if c=='tw' and group=='top':files=[f for f in files if f.name.startswith('taipei')]
  for q in sorted(files):
   obj=read(q)
   for x in obj.get('rows',[]):
    k=source+str(x['id']);n=x.get('numRatings') or x.get('v') or 0; r=x.get('rating') or x.get('r') or 0
    if n<100 or r<4.1 or x.get('permanentlyClosed') or not x.get('name'):continue
    if c=='tw':
     if x.get('address') and re.search('New Taipei|新北|Taichung|Taoyuan|Tainan|Yilan|Keelung|Kaohsiung',x['address']):continue
     if x.get('latitude') and (not 24.95<=x['latitude']<=25.21 or not 121.45<=x['longitude']<=121.67):continue
    info=dict(key=k,name=x['name'],category=x.get('category')or(', '.join(x.get('categories',[])[:3])),placeid=x.get('placeId'),r=r,v=n,url=x.get('url') or 'https://wanderlog.com'+(x.get('path')or''),listpage=obj['url'],date=obj['accessed'][:10],path=str(q.relative_to(root)))
    if k not in d or d[k]['v']<n:d[k]=info
 for x in read(root/f'islands/{c}.ta.json'):
  if not x.get('v')or x['v']<100 or x['r']<4.1:continue
  if x['key'] in d:continue
  d[x['key']]=dict(key=x['key'],name=x['name'],category=', '.join(x.get('cat',[])[:3]),placeid='',r=x['r'],v=x['v'],url=x['url'],listpage=x.get('listpage',''),date=x.get('date',''),path=str(f'islands/{c}.ta.json'))
 return d
def run():
 for c in cc:
  ids,placeids=known(c)
  d=gather(c);remainder=[]
  index={norm(n) for r in rows[c]for n in [r['name'],r.get('native','')]+r.get('alt',[])if n}
  for k,x in d.items():
   if k in ids or x.get('placeid') and x['placeid']in placeids:continue
   if not x['category']:continue
   if re.search(r'Hotel|Hostel|Resort|Serviced|Gym|Massage|Medical|Dental|Hairdresser|Tattoo|Cosmetic|Salon|Office|Hospital|^Transportation|Taxi|Airline|Flights|Airport transfer|airport service|Travel agency|Hair salon|car dealer|Dog park|health consultant|pregnancy|fitness|Clinic|dentist|Veterinary|physician|beauty|barber|legal|sports school|moving company|residential|nail salon|furniture store|cleaning service|driving school|agency|tutoring|Golf club|yoga|pet store|car repair|wedding|language school',x['category'],re.I):continue
   g=''.join(g for g in 'AFRSE'if evaluate(c,g,[x])['band'])
   if not g:continue
   if 'F'not in g and re.search('restaurant|bar|bistro|cafe|bakery|hawker|food court|seafood|tea house|Coffee shop|dessert',x['category'],re.I):continue
   dup='match' if norm(x['name']) in index else ''
   remainder.append([k,x['name'],x['category'],x['r'],x['v'],g,dup,x['url'],x['listpage'],x['date'],x['path']])
  print(c,len(d),len(remainder),collections.Counter(x[0][0]for x in remainder))
  save(c+'-gaps.tsv','key name category r v bands duplication url parent date path'.split(),sorted(remainder,key=lambda x:(x[6],-x[4])))
if __name__=='__main__':run()
