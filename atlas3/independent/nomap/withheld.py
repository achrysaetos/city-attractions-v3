from decisions import *
rows=[]
def flag(c,k,desc,decision,urls):
 a=venue(c,k)
 rows.append([c,k,a['name'],str(a['r']),str(a['v']),a['url'],desc,decision,' | '.join(urls)])
flag('ty','t34077231','Japanese Crafts Workshop offers distinct Asakusa classes. The Okubo address in its profile is also used for Shinjuku Sumo Club.','Withhold the provider rating. Tokyo chopsticks and kintsugi, separately rated 5.0 from 2,682 and 4.9 from 1,460 respectively, both use ZEN Asakusa at 1-27-2 Asakusa 10F. That studio is already represented by d21490695.',[viator('v465886P42')['url'],viator('v465886P43')['url'],viator('v5610033P1')['url'],activity('ty','p34080760')['listpage']])
flag('ky','t34300803','The profile gives a Shibuya office address. Jalan places Ninja Sanctuary on Arashiyama Square 2F at 3-25-2 Sagatenryuji Susukinobabacho. The building is OSM w162146061 at 35.014457, 135.677239.','Withhold the 901-review operator pair. The local Jalan venue has one review. A travel guide links an Arashiyama-specific ninja session with 88 reviews. Neither meets the minimum.',[page('nmNinja')['url'],'https://www.openstreetmap.org/way/162146061','https://www.kyoto-samurai.com/'])
d=source('../atlas2/raw/wl/ky/1854392.json')
assert 'CLOSED_PERMANENTLY' in str(d)[str(d).index('musubu'):str(d).index('musubu')+900]
flag('ky','t31386253','The exact Musubu sushi lesson is marked permanently closed at 266-2, 266-1 Daikokucho on the cached Google listing w13054132 checked 26 December 2026.','Withhold until a new address and current operating status are established. Retain the existing closure flag.',[d['url'],'https://wanderlog.com/place/details/13054132/musubu-exclusive-sushi-lesson-with-professional-sushi-chef'])
a=activity('ky','p34509120')
flag('ky','t34406202','A real product exists with a distinct 5.0 from 211 on 27 December for a private calligraphy workshop with kimono. The listing identifies only a traditional studio in Gion.','Withhold for an exact address. Calligraphy Kyoto with Chifumi is in a different district. Previously denied SORA domains were left untouched.',[a['url'],a['listpage']])
flag('ky','t25808501','The title names a cooking class and walk without an operator, street, district or identifiable kitchen.','Withhold. No subject-specific evidence links this activity to the Kyoto schools in the guide. The broad cooking-class category cannot resolve a pin.',[venue('ky','t25808501')['obs'][0]['listpage']])
save('withheld.tsv','city lead name listed_stars listed_count listing evidence decision related_sources'.split(),rows)
