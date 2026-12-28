"""Retest secondary plausible categories against public cards, including mismatched directory labels."""
from details import *
types_interest=rx(r'stationery|books?\b|bookshop|tea shop|cutlery|knives|antiques|art suppl|tea store|teahouse|souvenirs?|local history|arcade|workshop|traditional|historic|national|retro|art |artisan|paper store|pottery|handicraft|fabric store|woodwork|craft store|museum|flagship|vintage|night market|department store|record store|specialty store|jazz|market|shop(ping)? street|music venue|bonsai|lantern|calligraphy|cultural|theater|signature|shopping district|pedestrian street|factory tour|store museum|design store|cooking class|tea house|class |street|stalls?|observatory|public bath|遊楽|aquarium|shrine|temple|autumn|仏具|manga|pop culture|neighborhood|sightseeing|hawker|replica|omakase|wagashi|storehouse|botanical')
def suspects(c,alljobs,orig):
 seen=set(x['key']for x in orig)
 known={x['placeid']for x in orig if x.get('placeid')}
 seeds=[norm(y)for z in tsv(teamfile(c,'seeds.tsv'))for y in z[1:]if len(norm(y))>=5]
 for t in data(c).values():
  k='d'+str(t['id']);pid=t.get('placeId');name=t['name'];n=name+' '+t['category']
  if k in seen or pid and pid in known or t['id']in alljobs:continue
  if t['v']<100 or t['r']<4.1:continue
  n0=norm(name)
  focused=types_interest.search(n)
  s=next((x for x in seeds if x in n0 or n0 in x),None)if len(n0)>=5 else None
  if not(focused or s):continue
  paths=''.join(g for g in CODES if evaluate(c,g,[{**t,'key':k}])['band'])
  if not(paths or s or t['r']>=4.6 and t['v']>=120):continue
  if skipcat(t['category'])and not s and not re.search(r'(?:store|book|culture|stationery|game|park|shop|food|patisserie|pastry|art)',n,re.I):continue
  yield {**t,'seed':s or'','kind':category(t),'passes':paths or'-'}
def detect():
 jobs=read('checks/jobs.json')
 ids={t['id']for t in jobs};out=[]
 for c in names:
  orig=read('archive/'+c+'.json')['records']
  extras=list(suspects(c,ids,orig))
  extras.sort(key=lambda x:(not x['seed'],-x['v']))
  print(c,len(extras),len([x for x in extras if x['seed']]),flush=True)
  out.extend(extras)
 write('checks/morejobs.json',out)
 Path('checks/secondlook.tsv').write_text(''.join('\t'.join([x['city'],'d'+str(x['id']),str(x['r']),str(x['v']),x['name'],x['category'],x['passes'],x['seed']])+'\n'for x in out))
def augment():
 jobs=read('checks/jobs.json')
 ids={int(k.lstrip('d'))for k in Path('checks/extrajobs.txt').read_text().split()}
 extras=[q for q in read('checks/morejobs.json')if q['id']in ids and q['id']not in set(x['id']for x in jobs)]
 print('extra',len(extras),flush=True)
 write('checks/jobs.json',jobs+extras)
if __name__=='__main__':
 if '--expand'in sys.argv:augment()
 else:detect()
