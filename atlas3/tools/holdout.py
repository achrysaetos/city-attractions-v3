from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
from common.rule import *
from urllib.parse import urljoin
orig=dict(sh=[40,43,45,49,52,54,56,64,66,68,69,70,71,72,73],ty=[47,49,50,52,54,56,58,59,60,62,63,64,65,66,67],ky=[28,30,32,34,36,37,39,41,43,45,47,49,51,53,55],os=[32,34,35,39,41,43,45,46,48,50,51,53,54,56,58],sz=[0,1,2,3,4,34,35,36,37,38,39,40,41,42,43],bj=[31,33,35,37,39,41,43,45,53,55,57,58,59,60,61],tw=list(range(102,117)),hk=[0,1,2,3,6,7,8,9,10,11,13,14,15,16,17],sg=[9,10,11,12,13,14,15,17,18,19,20,21,22,23,24])
comments={
'sh':'Featured sights in reading order, then the museum list. Navigation, body links, repeats and tours omitted.',
'ty':'The first section is central Tokyo. Article order heavily favors this geography.',
'ky':'The first entries favor central Kyoto. The station article describes a visit to the modern building.',
'os':'Names in article order. Skips the date-specific Tenjin festival. Keeps Minoo Park as an out-of-city check.',
'sz':'Five named highlights, then ten additional listed attractions.',
'bj':'Featured attractions then historic sites. Hutongs and the Great Wall are broad groups.',
'tw':'The popularity links in the attraction search. Did not use sitewide navigation.',
'hk':'Public Top Picks card data in page order. Skips two transfer piers and a hotel. Retains buildings as possible sights.',
'sg':'Cards are alphabetical in this feed, so the first fifteen favor A to C. A packaged bus tour was skipped.'}
def holdout():
 report=[]
 for c in names:
  p=read('raw/public/'+c+'.index.json')
  extra=read('raw/public/'+c+'.cards.json')if c in ['sz','sg','hk']else{}
  rows=[]
  for j in orig[c]:
   tag=p['source']
   if c=='sg':
    obj=extra['cards'][j];label,u=obj['cardTitle_t'],obj.get('ctaUrl')or''
   elif c=='hk':
    label=[v for k,v in extra['labels']if k=='title'][j]
    u=[v for k,v in extra['labels']if k=='pageUrl'][j]
   elif c=='sz'and j<5:label,u=extra['lead'][j],tag
   else:
    g,label,u=p['guide'][j]
    assert g=='a'
   label=clean(label.replace('•','').split(' – ')[0].split(' - the No. 1')[0])
   rows.append([label,urljoin(tag,u)if u else tag])
  assert len(rows)==15
  print(c,' / '.join(z[0]for z in rows))
  for i,(name,url)in enumerate(rows,1):report.append(dict(code=c+'-'+str(i).zfill(2),name=name,url=url,publication=p['source'],accessed=extra.get('accessed',p['accessed'])[:10],note=comments[c]))
 result=json.dumps(report,ensure_ascii=False,indent=2)
 target=Path('calibration/editorial-control.json')
 if target.exists() and target.read_text()!=result:raise RuntimeError('Cannot alter fixed comparison file')
 target.write_text(result)
 print(hashlib.sha256(result.encode()).hexdigest())
if __name__=='__main__':holdout()
