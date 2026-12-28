from public import *
import collections
suffix={'bj':('294212','Beijing'),'sz':('297415','Shenzhen_Guangdong'),'sh':('308272','Shanghai')}
def getrecords(label,url):
 x=links(url); rec={}
 if x.get('failed'):return x
 city_id=re.search('Attractions-g(\\d+)',url)[1]
 for link,text in x['links']:
  m=re.match('https://www.tripadvisor.com/([a-zA-Z_]+)-g'+city_id+'-d(\\d+)-',link)
  if not m:continue
  if m[1] not in ['AttractionProductReview','Attraction_Review']:continue
  key=('t' if m[1]=='Attraction_Review' else 'p')+m[2]
  if name:=re.fullmatch(r'\d+\.\s+(.+)',text):
   rec[key]={'url':link,'key':key,'name':name[1],'listpage':url,'label':label,'date':x['date']}
  if (rate:=re.match(r'^(\d\.\d) .*?of 5 bubbles \(([\d,]+)\)',text)) and key in rec:
   rec[key].update(v=int(rate[2].replace(',','')),r=float(rate[1]))
 return {'url':url,'title':x['title'].split(')')[0][:75],'items':rec,'date':x['date']}
def source(c,code,page=0):
 city_id,cityname=suffix[c]
 return f'https://www.tripadvisor.com/Attractions-g{city_id}-Activities-{code}-'+(f'oa{page*30}-' if page else '')+cityname+'.html'
if __name__=='__main__':
 codes=sys.argv[1:]
 for code in codes:
  for c in suffix:
   path=Path('desk/ta-'+c+'.json')
   m=json.loads(path.read_text()) if path.exists() else {}
   url=source(c,code)
   if url in m:continue
   try:d=getrecords(code,url)
   except Exception as e: print(c,code,e);continue
   print(c,code,d.get('title'),len(d.get('items',{})),sum(1 for x in d.get('items',{}).values() if x.get('v',0)>=100),d.get('failed'),flush=True)
   m[url]=d; path.write_text(json.dumps(m,ensure_ascii=False))
   time.sleep(1.3)
