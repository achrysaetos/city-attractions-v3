"""Look only at publicly visible service descriptions for activities with uncertain venue identities."""
from programdetail import *
def where(t):
 for el in t.xpath('//script|//noscript|//header|//footer|//svg|//style|//iframe|//nav|//form|//*[contains(@class,"review") or contains(@class,"comment-") or contains(@class,"recommend-")]'):
  if el.getparent()is not None:el.drop_tree()
 desc=clean(' '.join(t.xpath('//meta[@name="description"]/@content')))[:280]
 locs=[]
 pattern=r'\b(?:[0-9]+F|[0-9]+-|Rm|No\.|F\/|station|stop|floor|venue|shop|workshop|meet|address|minutes|Avenue|Centre|center|main|Gion|Teramachi|Shijo|passaggio|sumo|Namba|OSAKA|HIRAKUZA|ZEN|Kyoto|Chopsticks|Kawaramachi|Tokyo|Shenzhen|Beijing|District|[a-z]+-ku|Mall|Manor|Mansion|Street|Road|Store|branch|line|mall|community|Tsim|Building|Bus|Hotel|landmark|location|Park|center)\b|Kyōto|[市丁目店路園村里街镇区區层楼號号馆站店場樓大厦町寺]'
 for el in t.xpath('//body//text()[normalize-space(.)]'):
  s=clean(str(el))
  if not 3<len(s)<580 or re.search('https?://|@|not be charged|cancellation|refund|free of charge|privacy|e-mail|terms|consent|customer|payment|canceled|full refund|booking information|HK\\$|advertising|policy|selection|availability',s,re.I):continue
  if re.search(pattern,s,re.I)and s not in locs:locs.append(s[:210])
 return dict(desc=desc,locs=locs[:37])
def lookup(terms,show=True):
 c=Client(8.8,allow=['www.klook.com'])
 for code in terms:
  r=items(code[:2])[int(code[2:])-1];f=Path('raw/program/address-'+code+'.json')
  if show:
   if not f.exists():continue
   p=read(f);print(code,p['desc'][:100],' / '.join(p['locs'])[:740])
  else:
   p=c.get(r['url'],f,where)
   if c.blocks:break
   print(code,len(p.get('locs',[])),flush=True)
if __name__=='__main__':
 ts=[s for s in sys.argv[1:]if not s.startswith('--')]or'ky07 os05 ky05 ky04 ky03 bj04 sz07 sz08 sz02 bj05 tw07 tw09 ty10 ty08 sg07 hk05'.split()
 lookup(ts,'--fetch'not in sys.argv)
