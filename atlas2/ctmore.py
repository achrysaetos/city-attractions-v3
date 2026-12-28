from acquire import *
def extras(t):
 return {int(re.search(r'/sight/\d+/(\d+).html',a.get('href'))[1]):a.text_content() for a in t.xpath('//a[contains(@href,"/sight/")]') if re.search(r'/sight/\d+/\d+.html',a.get('href'))}
def mobile(t):
 p=nextjs(t)['initialState']
 d=p.get('baseData') or {}
 z=select(d,'poiId poiName businessId poiEName poiType isPublished districtId districtName ggCoordinate coordinate isFree tagName shortFeatures commentScore commentCount address')
 z.update(select(d.get('openInfo') or {},'openStatusType openTime latelyOpenTime playSpendTime openStatus status'))
 shops=[];food=[]
 for v in (p.get('templateInfo') or {}).get('relatedRecTemplate',[]):
  for m in v.get('moduleList',[]):
   for i in m.get('relatedSuggestModule',{}).get('subModuleList',[]):
    if i['type'] in ('RESTAURANT','SHOP'):
     (shops if i['type']=='SHOP' else food).extend([select(x,'poiId name score commentCount themeTags distanceDesc') for x in i.get('itemList',[])])
 return dict(record=z,shops=shops,food=food)
def mob_file(city,id):return Path(f'raw/ct/{city}/mobile/{id}.json')
def mesh(city,f,more=False):
 if city=='sh':E=extras(tree('ctrip'))
 else:
  obj=f.page(f'raw/ct/{city}/links.json',CTPATH+'sight/'+CT[city]+'.html',lambda t:dict(rows=extras(t)))
  E={int(k):v for k,v in obj['rows'].items()}
 known=set(x['businessId'] for x in ct_rows(city,'s'))
 if more:E.update({x['businessId']:x['poiName'] for x in ct_base(city,'s') if x['poiId']!=x['businessId']})
 for i,(mid,name) in enumerate(E.items()):
  if mid in known and not more:continue
  path=mob_file(city,mid)
  result=f.page(path,'https://gs.ctrip.com/html5/you/sight/'+CT[city]+'/'+str(mid)+'.html',mobile,'cmsh' if city=='sh' and mid==735 else 'cmsh2' if city=='sh' and mid==736 else None)
  z=result.get('record') or {}
  if z.get('poiName')!=name or not i%10:
   print(utc(),i,city,mid,name,z.get('poiName'),z.get('commentScore'),z.get('commentCount'),flush=True)
def supplementary(city,mode):
 known={x['poiId'] for x in ct_rows(city,mode)}
 records=[]
 for f in Path('raw/ct/'+city+'/mobile').glob('*.json'):
  obj=load(f)
  if mode=='s':
   d=obj['record']
   if not d.get('poiId') or d['poiId'] in known:continue
   mid=d['businessId']
   known.add(d['poiId'])
   records.append(dict(d,date=obj['accessed'][:10],kind='s',page=1000,detailUrl=CTPATH+'sight/'+CT[city]+'/'+str(mid)+'.html',catpage=obj['url']))
  else:
   for d in obj['food' if mode=='r' else 'shops']:
    if d.get('poiId') in known or not d.get('score') or not d.get('commentCount'):continue
    try:records.append(dict(d,commentScore=float(d['score']),commentCount=int(d['commentCount']),date=obj['accessed'][:10],kind=mode,page=1000,catpage=obj['url']))
    except:continue
    known.add(d['poiId'])
 return records
if __name__=='__main__':
 f=Fetch(2.25)
 for job in sys.argv[1:]:
  city=job.split(':')[0];mesh(city,f,':' in job)
  print(city,[len(supplementary(city,m)) for m in 'srp'])
