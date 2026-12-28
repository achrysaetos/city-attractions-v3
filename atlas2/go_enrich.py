from enrich import *
def getlinks(t):
 return dict(links={a.text_content().strip()[:80]:a.get('href') for a in t.xpath('//a[contains(@href,"/cities/")]')})
if __name__=='__main__':
 f=Fetch(10.1)
 f.page("raw/top/regions-tw.json",HR+'Taiwan',getlinks)
 for c,sc in [('os',6.29),('ky',6.4),('hk',6.2),('ty',6.58),('sg',6.62),('tw',7.16)]:
  fetch_batch(f,c,sc)
