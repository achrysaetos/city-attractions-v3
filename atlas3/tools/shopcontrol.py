"""Independent of the core visitor test, and never proof of ratings on their own."""
from shopsample import *
from urllib.parse import urljoin
jp={'ty':['Shibuya 109','Mitsukoshi, Nihonbashi','Sunshine City','Aquacity Odaiba','Decks Tokyo Beach','DiverCity Tokyo Plaza','Tokyo Solamachi','Roppongi Hills','Tokyo Midtown, Roppongi','Yodobashi Camera, Akihabara','Shinjuku','Shibuya'],
'ky':['Takashimaya, Shijo','Daimaru, Shijo','Porta','Aeon Mall Kyoto','Bic Camera Kyoto Station','JR Kyoto Isetan','Kyoto Handicraft Center','Shijo Street','Teramachi','Shinkyogoku','Nishiki Market','Kyoto Station'],
'os':['Osaka Station City','Hankyu, Umeda','Daimaru, Umeda','Hanshin, Umeda','Takashimaya, Namba','Kintetsu, Abeno Harukas','Grand Front Osaka','Grand Green Osaka','Namba Parks','Tempozan Marketplace','Expocity','Rinku Premium Outlets']}
notes={'ty':'Shopping destinations in the guide with two districts. Generic names of electronics chains without a branch are omitted.','ky':'Station shops as named by the guide, followed by four streets or markets and Kyoto Station itself. Older listings can include closures.','os':'The last two retail complexes test the city boundary.','tw':'Concourse shops and destination complexes followed by the first market and shopping street listings on page one.','hk':'Named businesses in shopping cards. Branch identity still needs to agree.','sg':'Shopping visits among an alphabetical collection of city cards. The shopping link redirected to the general directory.','bj':'The mall and bookstore sections of the city shopping guide. Older names and closed branches can appear.','sh':'The first shops in the guide’s mall list, with Yuyuan Bazaar skipped as a market, not a store.','sz':'The electronics mall guide, then the first four on the broader mall list.'}
def pick(c):
 rows=[]
 def doc(suffix=''):
  return read(f'raw/public/{c}{suffix}.retail.json')
 def add(o,name,url=''):
  u=urljoin(o['source'],url)if url else o['source']
  rows.append(dict(code=f'{c}R{len(rows)+1:02}',source={'sg':'Visit Singapore','tw':'Taipei Travel','hk':'Hong Kong Tourism Board'}.get(c,'Japan Guide'if c in jp else'Travel China Guide'),name=clean(name),url=u,listpage=o['source'],date=o['accessed'][:10],sampling=notes[c]))
 o=doc()
 if c in jp:
  for label in jp[c]:add(o,label)
 if c=='tw':
  for i in [263,269,278,279,280,264,265,266,267,268,270,271]:
   t,n,u=o['guide'][i];label=re.split('Sunday|[0-9]{4}|Saturday',n)[0].strip().replace('—',' · ').replace('- the garment district',' garment district')
   add(o,label,u)
 if c=='hk':
  tt=[val for k,val in o['linked']if k=='title'];uu=[val for k,val in o['linked']if k=='pageUrl']
  for i in [4,5,6,7,8,10,13,14,15,16]:
   add(o,tt[i],uu[i])
  # Use the next two stores in the source feed, skipping municipal markets.
  for i in range(17,min(len(tt),len(uu))):
   if not re.search(r'market|street|road|pier|lane|quarter',tt[i],re.I):
    add(o,tt[i],uu[i])
    if len(rows)==12:break
 if c=='sg':
  o=read('raw/public/sg.cards.json')
  for i in [28,36,46,48,64,65,71,98,104,75]:
   q=o['cards'][i];add(o,q['cardTitle_t'],q['ctaUrl'])
 if c in ['sh','bj','sz']:
  files={'sh':[('-44',list(range(1,12))+[13])],'bj':[('-23',range(1,11)),('-27',[1,2])],'sz':[('-33',range(1,9)),('-40',range(1,5))]}[c]
  for page,levels in files:
   z=doc(page)
   for ix in levels:add(z,re.sub('^[0-9]+[.:] ','',z['titles'][ix]))
 assert 0<len(rows)<=12
 return rows
def freeze(cc):
 for c in cc:
  items=pick(c);dest=root/f'checks/{c}.R.check.json'
  if dest.exists():assert read(dest)==items
  else:write(dest,items)
  print(c,len(items),' | '.join(x['name']for x in items))
if __name__=='__main__':freeze(sys.argv[1:]or names)
