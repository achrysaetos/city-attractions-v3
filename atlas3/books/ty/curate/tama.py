def hac(i,cat,names,loc={},**kw):
 kw.setdefault('take','Named stops on the Hachioji route. Excludes transportation waypoints and related articles.')
 kw.setdefault('title',idx()[str(i)][6].split('｜')[0])
 G(i,cat,[(v,loc.get(j,'東京都八王子市'))for j,v in enumerate(terms(names),1)],lang='ja',**kw)
hac(904,'S','本立寺|傳法院|金剛院|信松院|善龍寺|了法寺|宗格院|吉祥院',note='The Hachioji pilgrimage includes eight temples. The special programme runs January 1 to 10 in this guide.')
hac(916,'FEFSS','高尾さんかく堂|高尾山ケーブルカー・リフト 清滝駅|天狗屋|大本山髙尾山薬王院|高尾山頂',loc={1:'高尾山口駅付近',3:'ケーブルカー高尾山駅周辺'},by='東洋大学 国際観光学部 杉本ゼミ',note='Visitor association and student collaboration. Check lift closing times, weather and trail alerts. The chairlift is a featured outing.')
hac(927,'SFEF','高尾山トリックアート美術館|タカオネキッチン|陶房武とんぼ|屋台ラーメンしゅんやっちゃん',by='東洋大学 国際観光学部 杉本ゼミ',loc={2:'高尾山口駅周辺',3:'JR高尾駅から徒歩約20分',4:'JR高尾駅周辺'},note='Visitor association and student collaboration. Confirm pottery reservations and evening food service.')
hac(936,'SASFFFSRR','片倉城跡公園|湯殿川桜並木|磯沼ミルクファーム|磯沼ミルクスタンド|FARM BASEL|淳ちゃん寿司|富士森公園|八王子メロンパン８０２ 八王子南口店|はちまるステーション',loc={4:'TOKYO FARM VILLAGE',5:'TOKYO FARM VILLAGE'},note='Katakura to Hachioji walk for cherry blossom season. Call ahead to confirm lunch service at 淳ちゃん寿司.')
hac(943,'SSR SS','片倉城跡公園|絹の道資料館|三井アウトレットパーク 多摩南大沢|牧野標本館|長池公園',take='Five stops on the Katakura to Minami-Osawa drive. Excludes a restaurant founded by the contributors’ grandparents.',note='Information as of December 2024. The university herbarium offers weekday public visiting only.')
hac(948,'SRFSR RRF','曹洞宗 金峰山 永林寺|ガトーショコラ専門店fam|ゆずや|富士見台公園|ガーデンズマルシェ|吉田観賞魚|グリーンギャラリーガーデンズ|ガーデンカフェオコジュ',note='December 2024 Minami-Osawa to Keio-Horinouchi walk. The last three stops are around Gardens Marche.')
hac(953,'A FSS F S SS A S A','甲州街道のいちょう並木|サンドイッチハウス メルヘン 西八王子駅南口店|八王子市中央図書館|図書館前の歩道橋|Cafe ENLARGE＋SE design|南浅川緑地|南浅川橋|陵南公園|旧甲州街道|熊野神社|昭和の散歩みち',loc={1:'西八王子駅から高尾駅方面',4:'八王子市中央図書館前',10:'東京都八王子市東浅川町1105'},take='Selected walks, viewpoints, food and neighbourhood landmarks. Omits the expired festival dates and ordinary crossings.',note='November 2024 ginkgo route. The footbridge is a specific viewpoint.')
hac(958,'RSFAARFFR','セレオ八王子北館|八王子市夢美術館|伊勢屋本店|ユーロード西放射線通り|桑都テラス|ZIMOTO STORE 八王子商店|ねこま|炭火焼き らくざ|つるや製菓',loc={6:'桑都テラス',7:'桑都テラス',8:'桑都テラス',9:'東京都八王子市旭町7-8、都まんじゅう'},note='July 2023 shopping and summer food guide. Verify shaved ice and eat-in availability.')
hac(963,'A A A S S R','西放射線ユーロード|中町黒塀|桑都テラス|まちなか休憩所 八王子宿|八王子市夢美術館|八王子織物工業組合直売店 べネック')
def cafes_hac(i):
 n=[re.sub(r'^[①-⑩]','',n.split('（')[0])for n in cc(i,'//h3')if i==968 and n!='その他の特集' or re.match('^[①-⑩]',n)][:5]
 ad=re.findall(r'住所[:：】](.+?) (?:電話|【営)',string(article(i)))
 assert len(n)==len(ad)==5
 return list(zip(n,ad))
G(968,'F',cafes_hac(968),title=cc(968,'//h1')[-1],lang='ja',by='東洋大学 国際観光学部 杉本ゼミ',changed='2026-01-23',note='Visitor association and student bakery feature. Check the printed Fil Park building address and exact bakery branch.')
G(972,'F',cafes_hac(972)+cafes_hac(975),parts=[975],title=cc(972,'//h1')[-1],lang='ja',by='東洋大学 国際観光学部 杉本ゼミ',changed='2026-01-23',take='Both halves of the student café feature covering the north exit, south exit and Mount Takao. Ten recommendations counted as one article.',note='The article excludes preschoolers from パぺルブルク. It repeats the same address for TAKAO COFFEE and タカオネキッチン. Confirm separately.')
G(803,'S','真照寺|石田寺|安養寺|高幡不動尊金剛寺|善生寺|延命寺|宗印寺',lang='ja',loc=re.findall(r'日野市[一-龥]+[0-9-]+',string(article(803)))[:7],note='The seven Hino temples issue special stamps January 1 to 7. Confirm temple hours independently of the stamp period.')
G(900,'SSSSSSS S A SS S A SS S','八坂神社|大昌寺|佐藤彦五郎新選組資料館|日野宿本陣|井上源三郎資料館|宝泉寺|新選組のふるさと歴史館|南平丘陵公園|かたらいの路|都立七生公園|都立多摩動物公園|高幡不動尊|向島用水親水路|石田寺|とうかん森|万願寺中央公園',lang='ja',loc=['東京都日野市']*16,take='Main Shinsengumi heritage stops on the short and long Hino walks. Omits ordinary directions and the museum flagged closed in the association index.',note='The guide dates from 2006 with a 2024 update. Confirm small museum opening days.')
omit('781','Hino history index. A prolonged museum closure is flagged separately.')
omit('815 827 838 846 854','Announcement pages without standalone public itinerary content.')
