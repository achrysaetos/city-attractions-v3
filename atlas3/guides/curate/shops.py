def shoparticle(i):
 return [string(t)for t in article(i).xpath('//article//strong')]
go39=[s.rstrip(' –')for s in shoparticle(39)if s not in ('–','')]
go39[0]='Shanghai A.P. Xinyang Fashion & Gifts Market'
go39[3]='Yangpu Flower, Bird and Antique Market 杨浦花鸟古玩市场'
G(39,'A'*6+'R'*16+'A'*12+'R',go39,loc={4:'隆昌路701号'},take='Markets, malls, shopping areas and photography store. First paragraph duplicates excluded.',note='Time-sensitive listings, including older department stores. Verify survival even after an editorial refresh.')
G(166,'E','Bar Rouge|Muse|MAO|M1NT|NO.88',tier='Reference',note='2012 nightlife. Closure and former-name checks only.')
M(199,'A','//article//strong',note='2012 snack streets. Check redevelopment and use the right block of road.')
M(212,'F','//article//strong',r='2-6',tier='Reference',note='2012 dining. Historical addresses and closures.')
M(235,'F','//article//strong',r='2 4',tier='Reference',note='Two tea houses. A 2012 account.')
bund25='Asia Building|Shanghai Club|Union Building|Nissin Building|China Merchants Bank Building|Danish Great Northern Telegraph Company|China Shipping Merchant Company|HSBC Bank Building|Customs House|Bank of Communications Building|China and Russia Road wins Bank|Taiwan Bank Building|AIA Building|Chartered Bank Building|Palace Hotel|Peace Hotel|Bank of China Building|Yokohama Specie Bank Building|Yangtze Building|Jardine Matheson Building|Glen Line Building|Banque de l’Indochine Building|Consulate-General of the United Kingdom'
G(254,'S'*23,bund25,loc=[s.rstrip(':')for s in shoparticle(254)[:23]],add='Huangpu Park 黄浦公园|Waibaidu Bridge 外白渡桥|City Sculpture Group|Chen Yi Square 陈毅广场|Valentine’s Wall|Sightseeing Tunnel',addtypes='SSSA SE',take='Bund façades by street number, plus surrounding squares and attractions',note='A historic use or tenant is not evidence of a current visit. Treat these as exterior views.')
M(264,'R','//article//li//strong',alt={2:'亨达利钟表公司',7:'亨得利钟表公司'},add='Shanghai Museum|Shanghai Urban Planning Exhibition Hall',addtypes='SS',take='Historic shops, shopping addresses and the two main museum stops.',note='Two watch shops have nearly identical transliterations. Verify by Chinese name.')
M(273,'SSESSSR','//article//strong',r='1-7',note='The government building is an exterior landmark only.')
G(280,'RSSSSE S R E S A SSS S SSS SS','Super Brand Mall|Science & Technology Museum|Jin Mao Building|Shanghai Oriental Pearl TV Tower|Shanghai World Financial Centre|Shanghai Disneyland Resort|Shanghai Tower|The River Mall|Shanghai Maglev|Century Park|Shanghai Huaxia Cultural Tourism Zone|Huang Yanpei Former Residence|Zhang Wentian Former Residence|Chuansha Park|Shanghai Ancient Folk Entertainment Village|Sunqiao Modern Agricultural Development Zone|Gaoqiao Martyrs’ Cemetery|Chuansha Martyrs’ Cemetery|Fu Jia Rose Church of Our Lady|Tang Geqiao deity of the Church of Our Lady',take='Pudong visitor attractions and smaller outlying suggestions. Transfer and exhibition centres and a proposed development excluded.',alt={19:'傅家玫瑰圣母堂',20:'唐基桥露德圣母堂'})
M(288,'SASAAAAAAA','//article//strong',note='2016 list. Old towns may be undergoing lengthy redevelopment.')
G(298,'ASSSS AASS A SSS AA A SE','Bund|Shanghai World Financial Centre|Jin Mao|Shanghai Tower|Oriental Pearl Tower|Nanjing Road Pedestrian Street|Huaihai Middle Road|Yuyuan Garden|City of God Temple|People’s Square|Shanghai Urban Planning Museum|Shanghai Museum|Jing’an Temple|Xintiandi|The former French Concession|Zhujiajiao Water Town|Science & Technology Museum|Shanghai Disneyland',take='Individual names from the ten main suggestions')
omit('7 56 72 87 111 302 317','Unranked blog hub, archive or list of articles.')
omit('127 144 179 191 294','Single location, one theatre or brief repeat of the fuller guides.')
