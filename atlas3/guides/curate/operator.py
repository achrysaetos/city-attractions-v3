# District chapters. Use authored visitor recommendations and their explicit restaurant sections, exclude logistics, intercity links and generic dishes.
def chapter(n,types,s,**kw):
 a=article(n)
 more=[]
 for q in a.xpath('//*[@id="artFlag"]//p'):
  t=string(q)
  if 'Address:' in t and t.split(':')[0]!='Special Fried Ribs with Spices':
   shop=t.split(':')[0];addr=t.split('Address:')[-1].split('See more')[0].split('Must-buy')[0]
   more.append((shop,addr))
 G(n,types,s,add=more,addtypes='F',take='District sights, named satellite stops and restaurant profiles where identifiable',**kw)
chapter(255,'SSSS','Gucun Park|Meilan Lake|Shanghai Museum of Glass|Folk Art Exhibition Hall',alt={4:'Baoshan International Folk Arts Exposition'})
chapter(265,'SSS','Shanghai Zoo|Propaganda Poster Art Centre|Zhongshan Park',note='One descriptive fried-ribs entry lacks a clear venue name.')
chapter(274,'SSA A','Shanghai Peace Park|Shanghai Postal Museum|1933 Old Millfun|Duolun Road')
chapter(281,'AASS SSSASEAS','The Bund|Nanjing Road|Yu Garden|Shanghai Museum on People’s Square|Madame Tussauds|Power Station of Art|Former Residence of Sun Yat-sen|Sinan Road|People’s Park|Bund Sightseeing Tunnel|Xintiandi|Old City God Temple',title='Huangpu District · traditional city center')
chapter(289,'ASAS SE','Nanxiang Ancient Town|Guyi Garden|Zhouqiao Old Street|Shanghai Auto Museum|Confucius Temple|Shanghai International Circuit',alt={5:'Jiading Confucius Temple'})
chapter(295,'SSSA AS','Jing’an Temple|Shanghai Natural History Museum|Moller Villa|Wujiang Road|Jing’an Villa|Shanghai Exhibition Center')
chapter(299,'ASSE','Fengjing Ancient Town|Jinshan City Beach|Jinshan Farmer Paintings Leisure Park|Shanghai Legoland Theme Park')
chapter(303,'ARSSE','Qibao Ancient Town|Shanghai International Brand Jewelry Center|Minhang Sports Park|Maqiao Ruins|Jinjiang Action Park')
chapter(308,'SSSS SA SSSSS AESE','Shanghai Tower|Shanghai World Financial Center|Oriental Pearl Tower|Jin Mao Tower|Shanghai Wild Animal Park|Chuansha Ancient Town|China Art Museum|China Maritime Museum|Long Museum|Natural Wild Insect Kingdom|Science and Technology Museum|Xinchang Ancient Town|Bund Sightseeing Tunnel|Ocean Aquarium|Shanghai Disney Resort',loc={9:'Pudong'})
chapter(314,'SASS','Changfeng Ocean World|M50 Creative Park|Jade Buddha Temple|Changfeng Park')
chapter(319,'ASSSSAE','Zhujiajiao Water Town|Dianshan Lake|Grand View Garden|Memorial Hall of Fushou Garden|Chen Yun Memorial Hall|Suzhou Creek|Oriental Land')
chapter(324,'ESSSEA','Shanghai Happy Valley|Sheshan National Forest Park|Chenshan Botanical Garden|The Square Tower Garden|Shanghai Film Park|Thames Town')
chapter(328,'AASSS SSAS ASASS','Binjiang Avenue|Xujiahui Shopping City|St. Ignatius Cathedral|Longhua Pagoda & Longhua Temple|Guilin Park|Shanghai Film Museum|Shanghai Long Museum|Fomer French Concession|Soong Ching Ling Memorial Residence|Wukang Road|Shanghai Botanical Garden|Hengshan Road|Shanghai Community Church|Wukang Building',alt={8:'Former French Concession',7:'Long Museum West Bund'},loc={1:'Xuhui',7:'Xuhui'})
chapter(331,'ARSA FFF','Fisherman’s Wharf|Shanghai International Fashion Center|Yangpu Bridge|Wujiaochang|Yixinzhai|Changzheng Roast Duck Restaurant|Tianchi Lamian Noodles Restaurant',loc={1:'Yangpu',5:'No.1503 Pingliang Road',6:'No.146 Yanji East Road',7:'No.1 Lane 577, Yanji East Road'})
from extract import sections,tinc
G(43,'AESEASAAAA','The Bund|Huangpu River night cruise|Shanghai Tower|Shanghai Disneyland|Nanjing Road|Yu Garden|City God Temple Area|Tianzifang|Hengshan Road|Zhujiajiao Water Town')
M(131,'S',[re.sub(r'^\d+\.\s*','',string(t))for t in article(131).xpath('//h2')],r='1-10')
M(214,'S','//h3',r='1-24',note='One repeated church entry collapsed. Check public hours and conditions at active churches.')
G(236,'S','Jade Buddha Temple|Jing’an Temple|Old City God Temple|Longhua Temple|Shanghai Confucius Temple|Jiading Confucius Temple|Donglin Temple|Zhenru Temple|Xiahai Temple|Fashan Nunnery|Ten-Thousand-Buddha Pavilion',note='One entry names two separate Confucian temples.')
M(396,'AAA SSAAAA SASAAA','//h2',r='1-15',swap={1:'Bund',2:'Nanjing Road',3:'Lujiazui'})
G(401,'ESSS EEAA AEES','Shanghai Disneyland Park|Shanghai Tower|Shanghai World Financial Center|Oriental Pearl Tower|Shanghai International Circuit|Shanghai Happy Valley|Huaihai Road|Hengshan Road|M50 Creative Park|Disc Cart Indoor Karting|Shanghai SMP Skatepark|Long Museum',note='Paragliding has no named operator or takeoff point.')
M(403,'AAFS SSASS A','//h2',r='1-10',swap={1:'Tianzifang',2:'Wukang Road',3:'Afternoon Tea in Moller Villa'})
M(405,'SASSSS SSSSSS','//h2',r='1-12')
def foodst():
 out=[];cats=''
 for n,d in sections(409):
  rd=re.sub('^\\d+\\s*','',n.split(':')[0]).strip()
  out.append((rd,''));cats+='A'
  if 'Recommended Restaurants:' not in d:continue
  for v in d.split('Recommended Restaurants:')[-1].split(' - Last updated')[0].split(', '):
   v=v.strip()
   if v=='Japanese Grilled Eel Over Rice':continue
   out.append((v,rd));cats+='F'
 G(409,cats,out,take='Street names and their explicit restaurant lists',note='Snack names without clear venue identifiers excluded. Keep market stalls and street labels separate.')
foodst()
def foodcard(n,first):
 names=tinc(n,first)
 G(n,'F',[(x,l)for x,y,l in names],alt={i+1:(x+' · '+y)for i,(x,y,l)in enumerate(names)if y},take='Named entries, with Chinese spellings and address clues when available',note='A chain entry is a lead at the brand level unless an individual branch is clearly identified.')
for j in [407,410,411,412,417,420,422,423,425,430,433,437,442]:
 foodcard(j,2 if j in (410,412,420,430)else 1)
chapter(474,'SEAS','Baowanrong Chinese Peking Opera Costume Art Gallery|Bihaijinsha Amusement Park|Huami Zhuanghang Scenic Area|Shanghai Haiwan National Forest Park')
def tcvenue(n,cat,tag='h2',limit=100,**kw):
 names=tinc(n,1,tag)[:limit];out=[]
 for k,(x,y,l)in enumerate(names):
  if n==449 and k==4:x='老凤祥银楼'
  out.append((x,l))
 G(n,cat,out,alt={i+1:(x+' · '+y)for i,(x,y,l)in enumerate(names)if y and not x.startswith('Chinese')},**kw)
tcvenue(514,'F','h3')
tcvenue(449,'R'*10+'FFFFF','h3',note='East Nanjing Road. Separates the shops and restaurant entries.')
tcvenue(609,'R'*10+'FFFFF','h3',note='West Nanjing Road. Retains historical names including Isetan for checking.')
tcvenue(455,'R'*11+'A'+'RRR')
tcvenue(459,'EEEFE FE EEF FFEEF',limit=15,note='The list includes historical clubs. A recent update date cannot establish that they remain open.')
tcvenue(463,'F',limit=20,note='Includes named hotel bars as individual stops. Hotel stays are excluded.')
M(469,'SSAAE AAE SFA','//h2')
M(605,'ASSASA SASA','//h2')
G(77,'AAAAAA AA','Nanjing Road|Huaihai Road|Yuyuan Bazaar|Tianzifang|Xintiandi|Yunzhou Curio City|AP Plaza|South Bund Fabric Market')
M(193,'RRRRR SSS ES','//h2|//h3',r='3-7 9-13')
G(117,'FRFFF E','Zhen Lao Da Fang|Shanghai First Food Hall|Wangjiasha Pastry Shop|Shen Da Cheng|Shao Wan Sheng|Dangdang Sightseeing Tram',loc={j:'Nanjing Road'for j in range(1,7)},take='Five specialty-food picks and the sightseeing tram')
G(150,'A SSS A S','Sinan Road|Former Residence of Zhou Enlai|Mei Langfang|Former Residence of Sun Yat-sen|Sinan Mansions|Fuxing Park',alt={3:'Former residence of Mei Lanfang · Sinan Road'},take='Historic homes, principal stops and the park')
G(168,'A SSSS SSSSS AAA E','Suzhou Creek|Waibaidu Bridge|Zhapu Road Bridge|Sichuan Road Bridge|Henan Road Bridge|Shanghai General Post Office|Former Consulate of UK|Shanghai Chamber of Commerce|Foursagade|Astor House Hotel|Siwenli|M50|Creation Garden|Suzhou Creek Cruise',take='Named bridges, historic buildings, creative areas and boat ride',note='The hotel is a historic building in this itinerary. Verify the spelling of Foursagade.',alt={9:'Sihang Warehouse 四行仓库'})
G(180,'SAS','Wukang Building|Ferguson Lane|Former Residence of Italian Consul General',loc={3:'390 Wukang Road'},note='Architectural itinerary. The former consul’s home has restricted entry.')
G(201,'R'*9+'SS','Golden Bell Plaza|Hong Kong Plaza|Libao Plaza|Shanghai Times Square|Kering Department Store|Pacific Department Store|Parkson Shopping Center|Shanghai Women’s Goods Shop|Gujin Underwear Store|former residence of Madam Soong Ching-ling|Shanghai Library',take='Named malls and Chinese shops in the shopping section and two walk highlights. Generic brand examples omitted.')
omit('93','Many clubs are historical. The venue list overlaps the specific bar guides.')
