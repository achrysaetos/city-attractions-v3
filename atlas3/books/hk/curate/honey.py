
hbase='//article//div[@class="entry-content"]'
def honey_h(n):
 return [deindex(x)for x in cc(n,hbase+'//h3|'+hbase+'//h4')if re.match(r'^\d+\.',x)]
def honey_a(n):
 return [x.split('Address : ')[-1].removesuffix(', Hong Kong')for x in cc(n,hbase+'//p')if 'Address : 'in x]
def honey(n,t,names,**kw):
 assert 'article-editorial' in article(n).xpath('//body/@class')[0]
 G(n,t,names,title=cc(n,'//h1')[0],**kw)
def honey_base(n,num):
 hs=honey_h(n)[:num];ad=honey_a(n)[:num]
 assert len(hs)==len(ad)==num
 return [(h,a.removeprefix(h+', '))for h,a in zip(hs,ad)]
def honey_first():
 hk=[(h.split(': ')[-1],a) for h,a in honey_base(275,8)]
 hk.extend([('Shanghai Street','Mong Kok'),('Goldfish Street','Mong Kok'),('Mong Kok Flower Market','Flower Market Road'),('Sneakers Street','71–73 Fa Yuen Street'),('Ladies Market','Tung Choi Street'),('Langham Place','8 Argyle Street'),('Grand Plaza','625 & 639 Nathan Road'),('Moko','193 Prince Edward Road West')])
 honey(275,'F'*8+'AAAAA RRR',hk,take='Food, independent shopping streets and malls')
 h=honey_base(285,8)
 h[1]=(h[1][0],'Central and Tsim Sha Tsui')
 h[4]=(h[4][0],'Multiple branches')
 h[5]=(h[5][0],'Kowloon and the New Territories')
 h[7]=('Dim Sum Here (Temple Street)','Shop 6–8, G/F, Wah Chi Mansion, 286–298 Temple Street, Jordan')
 honey(285,'F',h,note='For the eighth item the text and address identify Dim Sum Here. Its heading names a different restaurant.')
 south=honey_base(293,12)
 honey(293,'F'*8+'RREA',south,alt={5:'Seun Fat Noodles 順發粉麵'},note='Loft Stories is listed for workshops. Confirm the calendar before visiting.')
 z=honey_base(301,6)
 z.extend([('Family Trail','Yung Shue Wan to Sok Kwu Wan'),('Hung Shing Yeh Beach','Lamma Island'),('Power Station Beach','Lamma Island'),('Shek Pai Wan','Lamma Island'),('Lamma Art Collective','1/F, 23 Main Street, Yung Shue Wan'),('OSFO Studio','92A Main Street, Yung Shue Wan'),('Lamma Brand','75 Main Street, Yung Shue Wan'),('Lamma Vinyl Record Store','1/F, 45 Main Street, Yung Shue Wan')])
 honey(301,'F'*6+'ESSSSRRR',z,take='Food, walking, beaches, art and small shops')
honey_first()
honey(264,'S S S E S A E E E E A A A A S A A S A S A A S A S A S A S A A E E A A A A S','Kadoorie Farm and Botanic Garden|Dino Park|Hong Kong Wetland Park|Peak Tram|Victoria Peak|Lan Kwai Fong|Star Ferry|Ding Ding|Ocean Park|Hong Kong Observation Wheel|Tai Kwun|PMQ|Stanley|Aberdeen|Cape D’Aguilar|Hollywood Road|Cat Street|Hong Kong Park|Temple Street Night Market|Tsim Sha Tsui Clock Tower|Flower Market|Ladies’ Market|Kowloon Walled City Park|Goldfish Market|Avenue of Stars|Yuen Po Street Bird Garden|Chi Lin Nunnery|Tap Mun|10,000 Buddhas Monastery|Sharp Island|Tai O Fishing Village|Hong Kong Disneyland|Ngong Ping 360|Lamma Island|Cheung Chau|Mui Wo|Peng Chau|Big Buddha',take='Named highlights in geographic sections and family visits. Generic activities excluded.',note='Check current access, especially at coastal, island and monastic sites.')

