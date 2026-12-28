import httpx,re,time,lxml.html
from pathlib import Path
def download(jobs):
 for key,u in jobs.items():
  try:
   t=httpx.get(u,follow_redirects=True,timeout=14)
   print(key,t.status_code,str(t.url),flush=True)
   if t.status_code==200:
    doc=lxml.html.fromstring(t.content.decode('utf8','replace'))
    for x in doc.xpath('//script|//style|//svg|//noscript|//template'):x.drop_tree()
    txt=' '.join(' '.join(doc.itertext()).split())
    Path('debug/'+key+'.txt').write_text(txt)
    Path('debug/'+key+'.links').write_text('\n'.join([str(a.get('href'))+'|'+' '.join(a.text_content().split())[:100]for a in doc.xpath('//a[@href]')]))
  except Exception as e:print(key,type(e).__name__,flush=True)
  time.sleep(4)
if __name__=='__main__':
 download({'rail':'https://www.lta.gov.sg/content/ltagov/en/getting_around/public_transport/rail_network.html','play':'https://www.foodplayground.com.sg/','studio':'https://www.jewelchangiairport.com/en/attractions/ces.html','tram':'https://www.thepeak.com.hk/en/the-peak-tram','sgline6':'https://www.lta.gov.sg/content/ltagov/en/upcoming_projects/rail_expansion/circle_line_6.html','fort':'https://www.sentosa.com.sg/en/things-to-do/attractions/fort-siloso/','hkps':'https://www.thepeak.com.hk/en/getting-to-the-peak/how-to-get-to-the-peak'})
