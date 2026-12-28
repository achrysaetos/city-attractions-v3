"""Extract only venue-level public labels and public rating source labels in the rendered page document."""
import re,json
from visitor import norm
def extra(t,d):
 if not d['url'].startswith('https://www.klook.com/'):return
 out=[]; pubs=[]
 rx=r'(?i)^(?:(?:street|venue|poi|meeting|activity|place|location|merchant|operator|gathering|shop|site)[_-]?)?address(?:_?en)?$|^(?:venue|meeting|poi|shop|place|site|operator|merchant|supplier|location|reviewsource|rating_source|review_source)(?:[_-]?name)?$|^(?:location|meeting|location_point|gathering|departure)[_-]?point$'
 rxv=r'(?i)(?:\b[A-Za-z ]{1,20}\s+(box|bldg|bld|building|tower|street|dept|rd|lane|road|chome|city|floor|ave|tower|f[0-9]|store|shop|plaza|island|square|hall|building|avenue|station|pl[.]|ste[.]|workshop|class|academy|market|center|centre|court|plaza|ward|kyoto|osaka|tokyo|hong kong|singapore)\b|[号樓楼町街区通階路區道丁目大廈荘番橋里]|[０-９0-9]+-[０-９0-9]+|[0-9]{3}-[0-9]{4}|[0-9]+F|B[0-9]+|kintsugi|zen[- ]|urushi|chopstick|handmade|workshop|tradition|sushi|sake|osaka|kyoto|tokyo|香港|新加坡|京都|東京|大阪)'
 exclude=r'(?i)(?:[a-f0-9]{6,}|[0-9a-f]{4}-[0-9a-f]{4}-|^[.,]|http|www|\.com|@|[+][0-9]|[0-9]{8,}|\*\*|reviewed|href=|javascript|\.js|function|\.png|\.jpg|\{\{|api/|access token|customer|userId|member|travell?er|img/|Utm\b|account)'
 for txt in t.xpath('//script[not(@src)]/text()'):
  if len(txt)<50:continue
  ts=re.sub(r'\\u([0-9a-fA-F]{4})',lambda m:chr(int(m[1],16)) if not 0xD800<=int(m[1],16)<=0xDFFF else '',txt).replace('\\\"','"')
  for m in re.finditer(r'["\']?([A-Za-z_]{4,28})["\']?\s*:\s*["\']([^"\']{3,175})["\']',ts):
   if not re.fullmatch(rx,m[1]) or re.search(exclude,m[2]):continue
   v=norm(m[1]+' '+m[2])
   if v not in out:out.append(v)
  for m in re.finditer(r'"([^"]{5,170})"',ts):
   v=norm(m[1])
   if re.search(exclude,v) or not (re.search(rxv,v) or re.search('(?i)Tung Chung|CityView|YMCA|Hong Kong Dolphinwatch|Hong Kong Dolphin Watch|Tai O|東涌|大澳|港鐵站|集合|碼頭|香港海豚|新發展碼頭|觀豚|城景|油麻地',v)):continue
   if not re.search(r'(?i)(?:/activity/9-pink|/activity/22655-)',d['url']) and re.search(r'(?i)^[A-Za-z0-9.-]+$|^/|::',v):continue
   if re.search(r'(?i)(?:/activity/9-pink|/activity/22655-)',d['url']) and re.search(r'(?i)code of conduct|CityView|YMCA|tung chung|Kowloon|Tai O|Tai-O|MTR route|東涌|大澳|港鐵站|集合|碼頭|香港海豚|Jade Pier|Hong Kong Dolphinwatch|hong kong dolphin watch|新發展碼頭|觀豚|城景|油麻地',v):
    if v not in pubs:pubs.append(v)
   if not (re.search(r'\b[0-9 -]{2,9}|\d{1,3}丁目|[0-9]{1,4}号|[0-9]樓',v) or re.search(r'(?i)\b(?:Tripadvisor|Google|Viator|GetYourGuide|reviews? from|third.party)\b',v)):continue
   if re.search(r'\b(?:202[0-9]|201[0-9])\b|\b(?:kid|child|hour|minutes?|Review|tour\b|ticket)\b',v,re.I):continue
   if v not in pubs and not any(v in k for k in out):pubs.append(v)
 d['venue_labels']=out[:20]
 d['public_location_text']=[k for k in pubs if not re.search(r'(?i)[a-f0-9]{6,}|[A-Za-z0-9]{30,}',k)][:12]
 print('venue',str(out[:4])[:200],str(pubs[:2])[:155])
