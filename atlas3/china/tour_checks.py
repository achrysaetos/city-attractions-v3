from ta_study import *
from urllib.parse import unquote
def extract(z):
 url=z['url']
 try:
  r,t,d=get(url)
  if t is None:return {'url':url,'failed':r.status_code}
  s=unquote(r.text).replace('\\','')
  rtxt=' '.join(b.strip() for b in t.xpath('//body//text()[not(ancestor::script) and not(ancestor::style)]') if b.strip())
  starts=re.findall(r'"type":"START".{1,1100}?"centre":\{"latitude":[\d.]+,"longitude":[\d.]+\}',s)
  starts=list(dict.fromkeys(starts))
  if not starts:
   starts=re.findall(r'(?:"START".{1,350}?|"meetingPoints".{1,400}?)"readableFormat":".{1,100}"\}',s)
   starts=list(dict.fromkeys(starts))
  vend=[a for a in t.xpath('//a[@href]') if 'Attraction_Review-' in a.get('href') and 'Reviews-' in a.get('href')]
  return {'url':url,'date':today(),'op':list(dict.fromkeys(a.get('href').split('-Reviews-')[-1].replace('_',' ')[:72] for a in vend))[:9],'start':starts[:1],'venue':t.xpath('//head/title/text()')[:1]}
 except Exception as e: return {'url':url,'failed':str(e)}
if __name__=='__main__':
 m=Path('desk/ta-tour.json')
 q=json.loads(m.read_text()) if m.exists() else {}
 for c in ('bj','sh','sz'):
  for z in rows(c,100):
   if z['key'] in q or z['label'] not in ('c36-t203','c36') or z['key'][0]!='p':continue
   data=extract(z);q[z['key']]=data
   print(z['key'],str(data)[:930],flush=True)
   m.write_text(json.dumps(q,ensure_ascii=False))
   time.sleep(2.2)
