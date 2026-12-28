def ki(i,c,n,**kw):
 kw.setdefault('title',idx()[str(i)][6].split(' | ',1)[1])
 kw.setdefault('kind','Municipal school excursion itinerary')
 G(i,c,n,lang='ja',**kw)
ki(618,'S','広隆寺|永観堂|六波羅蜜寺|三十三間堂|泉涌寺|東寺|鞍馬寺|三千院|神護寺',take='Six stops on the image-study course and three additional temples listed for their exhibitions. Some figures are available only during temporary openings.')
ki(623,'S','二条城|平安神宮|銀閣寺|大徳寺・大仙院|金閣寺|龍安寺',tier='Reference',take='Brief matching of gardens to styles and historical periods.')
ki(627,'S','北野天満宮|高台寺|豊国神社|方広寺|醍醐寺',take='Hideyoshi itinerary with five historic locations. Excludes lost structures mentioned in the historical overview.')
ki(630,'AAAA SS AAA','島原|西陣|上七軒|三条通周辺|中京郵便局庁舎|京都府京都文化博物館別館|二年坂|三年坂|伏見桃山',loc={9:'酒蔵・材木町'},take='Six historic areas, separating the two slopes. Includes two examples of Western architecture on Sanjo.',note='View private homes from the public street.')
ki(633,'S','三十三間堂|清水寺|四条大橋|高瀬川一之舟入跡|丸太町橋|金閣寺|仁和寺|野宮神社|落柿舎',take='School itinerary pairing each literary location with the corresponding work and author.')
ki(636,'SSASAE','大徳寺|茶道資料館|表千家・裏千家家元付近散策|銀閣寺|哲学の道|南禅寺',loc={6:'抹茶体験'},note='Tea-history itinerary. Walk around the family school exteriors only. Check advance participation requirements at Nanzenji. School offers may have restrictions.')
ki(639,'SSSSSSA','八木邸|二条城|京都御苑|円山公園|京都霊山護国神社|霊山歴史館|木屋町界わい',loc={1:'新選組 屯所跡',2:'大政奉還の舞台',3:'蛤御門・猿ヶ辻',4:'坂本龍馬と中岡慎太郎像',5:'坂本龍馬や木戸孝允のお墓',7:'池田屋跡・近江屋跡'},take='Bakumatsu historical route. Some named sites survive as memorials.')
ki(642,'S','北野天満宮|白峯神宮|平安神宮|八坂神社|清水寺|伏見稲荷大社',tier='Reference',take='Very short list associating sites with prayers. Excludes Jishu Shrine due to closure information in G129.')
ki(645,'S','西本願寺|二条城|龍安寺|金閣寺|下鴨神社|銀閣寺|清水寺|天龍寺|仁和寺|醍醐寺',tier='Reference',take='Two short heritage itineraries, deduplicating the repeated stops.')
ki(648,'SSSSSS SSASSS','亀山公園|野宮神社|清凉寺|雲林院|紫式部の墓|平安神宮|渉成園・河原院跡|六道珍皇寺|夕顔町|京都御苑|梨木神社|廬山寺',loc={1:'嵐山',5:'堀川鞍馬口'},take='The Genji connections on routes A and B. Route C is in Uji. Omits the closed Costume Museum.',note='The guide says the Costume Museum is closed for approximately three years beginning April 1, 2025. For Kameyama, see G559.')
for i,dt,name,place,what in [
 (677,'2016-06-17','地主神社','京都市東山区清水1丁目','Old school visitor page. The newer repair closure in G129 supersedes the opening hours.'),
 (678,'2026-01-15','風俗博物館','京都市下京区堀川通新花屋町下る（井筒左女牛ビル５階）','The closure warning in the title and hours section supersedes the normal opening hours.'),
 (679,'2009-03-27','南禅寺','京都市左京区南禅寺福地町','Historical school-trip terms for zazen and physical access. Confirm current arrangements. This entry does not establish public participation in tea activities.')]:
 ki(i,'S',name,changed=dt,tier='Reference',loc=[place],kind='Municipal school visitor information',take='Single-site access check.',note=what)
