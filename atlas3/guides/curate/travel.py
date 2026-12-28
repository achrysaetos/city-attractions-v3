# Curated AFAR lists. Their individual cards were often timestamped 2021 or earlier.
def afar(n,types,omit=(),**kw):
 out=[]
 for i,a in enumerate(article(n).xpath('//main//div[@class="PagePromo-title"]'),1):
  if i in omit:continue
  out.append((string(a),next(iter([string(y)for y in a.getparent().xpath('./div[@class="PagePromo-address"]')]),'')))
 G(n,types,out,**kw)
afar(48,'F',(4,10),note='Excludes a hotel profile and a pop-up supper club. Check historical addresses.')
afar(65,'RRRRA RRRRR AAR RA'.replace(' ',''),note='A historical shopping list. Some markets and boutiques have since moved or closed.')
afar(81,'FSE')
afar(97,'RSAAFFFS AASFS SAS FFA'.replace(' ',''),(20,),tier='Reference',note='Excludes Hangzhou. Includes some cards reused in other AFAR itineraries.')
afar(120,'ASAAEASSS',alt={1:'Nanxiang',5:'Shanghai Film Park · Chedun'},note='The Nanxiang item describes the suburb in Jiading, despite a stray street label.')
G(136,'AFAFS AFASA SSS'.replace(' ',''),'Yongkang Road|Griffin Coffee|Ferguson Lane|A Niang Mian|Shanghai Propaganda Poster Art Centre|Old Town|Deda Coffee|Shanghai Folk Custom Market|Yu Garden|Longhua|Yuz Museum|Long Museum|Longhua Temple',note='The first heading also says Jing’an District. Use the named road and the listed sites individually instead of asserting they share a district.')
omit('20','Brief overview refers to a partner meal and two general walking areas.')
# WTG city guides.
wt='//article//h2|//article//h3|//article//h4|//article//h5'
M(52,'AAAAA SSS AS',wt,r='3-12',note='Yu Yuan Gardens and Bazaar is a paired sight and market.')
G(68,'SEE SA EEEE'.replace(' ',''),'Oriental Pearl Tower|Huangpu River cruise|Suzhou Creek open-top cruise|Fuxing Park|Bund|Happy Valley|Shanghai Disney Resort|Dino Beach|Bund Sightseeing Tunnel',take='Named activities, parks and endpoints in five entries')
G(84,'RRRA AAAA AAAA RRRRR'.replace(' ',''),'Plaza 66|Three on the Bund|Bund 18|Nanjing Xi Lu|Xintiandi|Xinle Lu|Fuxing Lu|Taikang Lu|Changle Lu|Yu Yuan Gardens and Bazaar|Old Street|Dongtai Road Antiques Market|Chinese Printed Blue Nankeen Exhibition Hall|Suzhou Cobblers|Spin|Hu & Hu Antiques|Parkson',loc={1:'Nanjing Lu',13:'24, Lane 637, Changle Lu',14:'17 Fuzhou Lu',15:'Building 3, Lane 758 Julu Lu',16:'1685 Wuzhong Lu',17:'Shaanxi Lu'},take='Named streets, shops and markets in the body')
M(103,'F',wt,r='3-5 7-9 11-13')
M(125,'FFFEEE EEE'.replace(' ',''),wt,r='3-5 7-9 11-13')
