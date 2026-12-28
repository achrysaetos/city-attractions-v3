"""Estimate the age of a relocation reference, logging only dates and address fragments."""
from rare import *
def dates(t):
 s=clean(' '.join(t.xpath('//body//text()[not(ancestor::script or ancestor::style or ancestor::svg or ancestor::noscript)]')))
 d=[]
 for m in re.finditer('relocated to|moved to|new location|3F|2 Chome|Shinsaibashi|移転',s,re.I):
  part=s[max(0,m.start()-300):m.end()+500]
  info=sorted(set(re.findall(r'(?:20[12][0-9]|[A-Z][a-z]{2} [0-9]{1,2}, 20[12][0-9]|June 1st|[0-9] Chome[-0-9]+|[0-9]F|[0-9]+(?:st|nd|rd|th) floor|[0-9]+階)',part,re.I)))
  if info and [m[0],info]not in d:d.append([m[0],info])
 return dict(chronology=d,card=extract(t)['row'])
x=read('raw/verify/os-w5896732-check.json')
c=Client(8.3)
r=c.get(x['url'],'raw/verify/os-w5896732-move.json',dates)
print(r.get('chronology'))
