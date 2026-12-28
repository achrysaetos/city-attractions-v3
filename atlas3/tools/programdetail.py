"""Identify the particular venue, operator or meeting point shown on a public activity page. Save no reviews."""
from showcontrol import *
queue='ky03 tw07 bj03 sz03 os05 sh05 hk09 sg08 ty08 ky04 tw09 bj05 sz02 os10 hk05 sg09 ty10 ky05 tw01 bj08 sz05 os02 sg07 ty03 ky07 tw05 bj10 sz01 os08 sh03 hk08 sg03 ky08 tw04 bj04 sz06 os03 sh10 hk07 sg04 ky10 tw06 bj07 sz09 os07 ty09 hk10 sg10 tw08 bj09 sz08'.split()
def identify(t):
 ttl=clean(' '.join(t.xpath('//title/text()')))
 bits=[]
 for el in t.xpath('//*[self::h1 or self::h2 or self::h3 or self::h4 or self::p or self::div or self::span or self::li or self::a]'):
  if len(el)>7 or any('review' in (n.get('class')or'').lower()for n in [el,*el.iterancestors('*')]):continue
  b=clean(el.text_content());style=el.get('class')or''
  if not 3<len(b)<240:continue
  if re.search('address|departure|venue|meet-|locat|contact-info|arrive|operator|pickup',style,re.I) or re.search(r'address|meet(?:ing)? (?:at|point)|departure point|depart from|street|road|[0-9](-[0-9]+){1,3}|[0-9]+ Chome|location|(?<![A-Za-z])exit (?:[0-9]+|[A-K])\\b|presented by|operated by|walk from|workshop is|experience at',b,re.I):
   if re.search(r'@[a-zA-Z0-9.]+[.]|Whatsapp|telephone|date change|change of date|CVV|payment method',b,re.I):continue
   if b not in bits:bits.append(b)
 return dict(title=ttl[:116],cues=bits[:14])
def run(terms):
 c=Client(7.9,allow=['www.klook.com'])
 for code in terms:
  r=items(code[:2])[int(code[2:])-1]
  page=c.get(r['url'],'raw/program/'+code+'.json',identify)
  if c.blocks:break
  print(code,page.get('title','')[:44],len(page.get('cues',[])),flush=True)
if __name__=='__main__':
 if '--fetch'in sys.argv:run(sys.argv[2:]or queue)
 else:
  for code in sys.argv[1:]or queue:
   path=Path('raw/program/'+code+'.json')
   if path.is_file():
    v=read(path);print(code,v['title'][:34],' / '.join(v['cues'])[:340])
