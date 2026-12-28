from visitor import norm, HERE, absolute_labeled_links
from pathlib import Path
import re,hashlib,json
def collect(t,d):
 if d['url'].startswith('https://www.hkdolphinwatch.com/booking'):
  for el in t.xpath('//form|//input|//textarea|//select|//script|//iframe|//noscript|//button'):
   if el.getparent()!=None:el.getparent().remove(el)
 pieces=[]
 for x in t.xpath('//main//*[self::p or self::h1 or self::h2 or self::h3 or self::li or self::address or self::time]|//article//*[self::p or self::h1 or self::h2 or self::h3 or self::li or self::address or self::time] | //body//p | //body//time | //body//h1 | //body//h2 | //body//h3 | //body//td[not(.//td)] | //body//span[not(*)] | //body//div[not(*)] | //body//li[not(*)]'):
  if any(re.search('footer|nav|comment|reply|posted-by|share|login|review|testimonial|contact-form|post-author',a.get('class','')+' '+a.get('id',''),re.I)for a in list(x.iterancestors())+[x]):continue
  tx=norm(' '.join(x.itertext()))
  if not tx or len(tx)>2500:continue
  for v in re.split(r'(?<=[?!.])\s+|[。！]',tx):
   if re.search(r'(?i)https?:|[*]|@|home address|no[.]? \d|[+](?:86|852|886)|[0-9]{6,}|[0-9]+(?:-[0-9]+){1,3}\s*(?:room|lane|alley|apartment|apt)|unit [0-9]|room [0-9]|contact me|we[ -]?chat|phone|call us',v):continue
   if '/booking' in d['url'] and not re.search(r'(?i)meet|pick[ -]?up|leave|departs?|departure|harbor|pier|return|noon|operator|sail|boat|board|hours|GMT|[1-9][0-9]?:[0-9]{2}|Tung Chung|Lantau|Cityview|YMCA|sundays?|station',v):continue
   if '/contact/' in d['url'] and not re.search(r'(?i)metro|subway|train station|meeting point|exit|public class|course schedule|meeting location',v):continue
   if '/contact/' in d['url'] and re.search(r'(?i)apartment|residential|home|room|road|street|building|floor|suite|[0-9]{3,}',v):continue
   if re.search(r'(?i)[0-9]{4}|Xinyi|Taipei|tour|MRT|Shilin|Dadaocheng|Daan|market|Dihua|meet|gather|venue|Gongguan|Da’an|food|calligraphy|stroke|writing|rice paper|brush|Wangfujing|Hilton|dynasty|Sunworld|hotel|class duration|public class|private class|meet(?:ing)?(?: place| point| at)|\b(exit|station|stop|metro|subway|venue|location|schedule|available|shanghai)\b|school|booking',v) and v not in pieces: pieces.append(v[:250])
 if d['url'].endswith('/booking_a.php'):
  for x in t.xpath('//body//text()[not(ancestor::form or ancestor::script or ancestor::style or ancestor::noscript or ancestor::input)]'):
   tx=norm(x)
   if not re.search('(?i)Tung Chung|New Development Pier|Cityview|YMCA|Tong Fuk|Tai O|Kowloon|MTR station|Sundays?|Lantau|boarding point',tx):continue
   if re.search(r'(?i)(?:@|[+]\d|[0-9]{6,}|mail|phone|name of|[0-9]-[0-9]-[0-9]|https?://)',tx):continue
   if tx and tx[:225] not in pieces:pieces.append(tx[:225])
 if re.search('hkdolphinwatch[.]com|sokichi[.]co[.]jp',d['url']):
  d['related']=absolute_labeled_links(t,d['url'],r'(?i)meeting|booking|reservation|departure|tour|access|visitor|experience|about|trip|location|address|faq|meeting|departure|programme|schedule|dolphin(?:s)?/|kiriko|shop|company|information|予約|体験|アクセス|所在地|会社情報|会社概要')
  print(list(d['related'])[:10])
 if d['url'].startswith('https://taipeieats.com/'):
  d['related']=absolute_labeled_links(t,d['url'],r'/[^/]*(taipei|food|tours?|dadaocheng|xinyi|market|faq)[^/]*/?$')
  print(list(d['related'])[:10])
 d['visitor_facts']=pieces[:24]
 print(*pieces[:10],sep='\n')
 path=HERE/'evidence'/'official'
 path.mkdir(exist_ok=True,parents=True)
 (path/(hashlib.sha256(d['url'].encode()).hexdigest()[:16]+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2))
