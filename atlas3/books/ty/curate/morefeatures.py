omit('235 239 243 244 245 246 247 248 249 251 253 254 255 256 257 258 259 260 261 262 263 264','Publisher landing, transit or category page. Select individual features separately.')
omit('267 268 269 273 278 285 286 287 290 298 299 302 310 311 322 323 352 369 376 388 394 398 402 406 410 414 418 422','Topic, archive or navigation pages rather than a substantive guide.')
omit('276 292 304 316 327 338','Bath association index, etiquette and seasonal announcements. Retain material access cautions separately.')
def ea_read():
 d=article(277).xpath('//*[contains(@class,"duet--article--map-card")]')
 out=[]
 for j,x in enumerate(d,1):
  n=string(x.xpath('.//h2')[0])
  adr=string(x.xpath('.//ul/li[not(contains(.,"Book a table"))]')[0])
  adr={2:'Kiyosumi Shirakawa',4:'Tsukishima, Chuo City',6:'Tokyo 103-0022, 中央区, temaki counter in retail shop',8:'Four Seasons Hotel Tokyo at Marunouchi',10:'',36:'Daikanyama, 桜丘町, 渋谷区'}.get(j,adr)
  out.append((n,adr))
 assert len(out)==38
 return out
ea_extras=[(x,'Azabudai Hills, Minato') for x in ('Sushi Saito','Arabica Kyoto','Kawamura','Pelican Café','Sembikiya','Shogun Burger','Sobamae Yamato')]
G(277,'FFFA FFFFFFFFFF R FFFFFFFFFFFFFFFFF R FFFFF FFFFFFF EFF',ea_read()+ea_extras+[('Tokyo Cook','Sougo, Roppongi Green Building 3F'),('Kagari Ramen','Roppongi Hills'),('Butagumi','Roppongi Hills, Metro Hat B2')],take='All 38 editorial recommendations, plus individually named alternatives in Azabudai Hills, two alternate Roppongi Hills branches and the school at Sougo.',note='October 2026 revision. Some location fields are incomplete. The writer also contributed to the AFAR Tokyo articles.')
G(282,'AFAESA R A F SS AARRSR SF F A F SAAS FARR R F F SS R R F A S A AA S S A AF R F S F R SSSSF','Asakusa|Misojyu|Nakamise Dori|Ganso Sample|Senso-ji|Kappabashi|Kama-Asa|Ameya Yokocho|Yabu Soba|Ueno Park|Tokyo National Museum|Akihabara|Ginza|Natsuno|Ito-ya|Maison Hermès|Ginza Six|Issey Miyake Cube|Toraya|Ginza Kyubey|Tsukishima|Bar Orchard|Meiji Jingu Shrine|Takeshita Dori|Omotesando|Nezu Museum|Yanmo|Daikanyama|Kamawanu|Tsutaya T-Site|Kapital|Pizza Marumo|L’ambre|Yoyogi Park|Shinjuku Gyoen National Garden|Isetan|Nakano Broadway|Zingaro|Koenji|Otaguro Gardens|Nishi-Ogikubo|Asagaya|Pearl Center|Ghibli Museum|Inokashira Koen Park|Shimokitazawa|Shibuya Crossing|SG Club|Shibuya Hikarie|D47 Shokudo|Hama-rikyu Gardens|Ginza Kagari|Azabudai Hills|teamLab Borderless|Mori Art Museum|21_21 Design Sight|National Art Center, Tokyo|Eureka!',loc={2:'Asakusa',3:'Asakusa',4:'Asakusa, wax food class',7:'Kappabashi',9:'Ueno',14:'Ginza',15:'Ginza',16:'Ginza',18:'Ginza',19:'Ginza',22:'Ginza',27:'Omotesando',29:'Daikanyama',30:'Daikanyama',31:'Day two denim shopping',32:'Ebisu',33:'Shinjuku',36:'Shinjuku',38:'Nakano Broadway',40:'Ogikubo',43:'Asagaya',48:'Shibuya',50:'Shibuya Hikarie',54:'Azabudai Hills'},add='Ogikubo|Kichijoji|Shibuya|Roppongi|Prada|Chidorigafuchi Park|Roku|Bear Pond Espresso',addtypes='AAAASSRF',take='Named Tokyo itinerary stops and architectural highlights. Excludes lodging, booking links and Sushiro without a specified branch.',note='Yukari Sakamoto also writes the Eater guide. The two publications share a point of view.')
