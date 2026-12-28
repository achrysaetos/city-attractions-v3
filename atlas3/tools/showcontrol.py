"""Trace a purposive set of near-miss risks to specific physical programs. No Klook scores enter the model."""
from programs import *
choices={
 'sh':[(0,'Shanghai Disneyland'),(2,'Xu Yan Shanghai'),(3,'Qushui Lanting Shanghai'),(4,'Shanghai Happy Valley'),(5,'Huangpu River night cruise'),(8,'L+SNOW Indoor Skiing'),(28,'Shanghai Eternal Love'),(36,'LEGOLAND Shanghai'),(40,'Bund Sightseeing Tunnel'),(42,'Jin Mao Tower Skywalk')],
 'ty':[(0,'Tokyo Disney Resort'),(3,'teamLab Borderless'),(5,'Daikoku car meet'),(6,'Akiba Kart Shibuya'),(7,'teamLab Planets'),(10,'Sanrio Puroland'),(11,'Warner Bros. Studio Tour Tokyo'),(23,'Samurai Show with bento'),(25,'Kimono Miyabi at Asakusa Station'),(27,'Tokyo chopstick-making workshop')],
 'ky':[(0,'teamLab Biovortex Kyoto'),(1,'Hozugawa River Boat Ride'),(3,'Vintage coin ring workshop'),(4,'Teramachi kimono and matcha ceremony'),(5,'Kyoto sumo show and challenge'),(6,'Samurai Ninja Museum Kyoto'),(8,'Gion chopstick-making workshop'),(9,'Ookini kimono experience'),(10,'Osaka sumo audience challenge'),(34,'Kintsugi workshop in Gion')],
 'os':[(0,'Universal Studios Japan'),(4,'Dotonbori Naniwa sightseeing boat'),(6,'MIRACLEWORLD Osaka'),(7,'Cup Noodles Museum hands-on workshop'),(8,'Osaka sumo audience challenge'),(10,'teamLab Botanical Garden Osaka'),(29,'Street Kart Osaka'),(30,'JAPANKART Osaka Castle'),(31,'Solaniwa Onsen'),('m16','Namba chopstick-making workshop')],
 'sz':[(1,'Tenz Futian Port'),(4,'KP-FUN Super Party'),(5,'Shenzhen technology and robotics tour'),(6,'Huafa Ice and Snow World'),(7,'KP-FUN Fun Street'),(8,'Xuyan Shenzhen'),(9,'Shuiguo+ Shawei'),(10,'Yanyue Houhai'),(11,'Hengyuan Hailifang'),(23,'Window of the World')],
 'bj':[(2,'Universal Studios Beijing'),(6,'POPLAND Beijing'),(8,'Beijing Imperial Banquet'),(24,'Yuxiandu Royal Cuisine Museum dinner'),(31,'Old Beijing hutong rickshaw tour'),(36,'Happy Valley Beijing'),(38,'Shuiguo+ Heshenghui'),('m12','Beijing Hanfu costume experience'),('m17','Qushui Lanting Sihui'),('m19','Qing Dynasty costume experience')],
 'tw':[(6,'The Village Spa'),(11,'Spring City Resort hot springs'),(24,'Shifen sky lanterns'),(25,'Kuo Yuan Ye pastry workshop'),(26,'VIC WANG ring workshop'),(27,'CAME perfume blending at Dongmen'),(29,'Traditional Taiwanese cooking class'),(30,'ARTIST mosaic lamp workshop'),(32,'Pottery workshop'),(33,'Maokong Gondola')],
 'hk':[(0,'Hong Kong Disneyland'),(1,'Peak Tram'),(2,'Ngong Ping 360'),(3,'Ocean Park Hong Kong'),(4,'Luxury Dreamer harbour cruise'),(6,'Aqua Luna harbour cruise'),(10,'Ding Ding Foodie Tour'),(23,'Temple Street open-top bus'),(28,'Hong Kong Dark Side walk'),(33,'Star Ferry harbour tour')],
 'sg':[(0,'Universal Studios Singapore'),(4,'Night Safari'),(6,'Jewel Changi attractions'),(7,'Visions of Magic'),(8,'Singapore Cable Car'),(9,'Wings of Time'),(10,'Singapore River Cruise'),(24,'MONOPOLY in Katong and Joo Chiat'),(26,'Big Bus Singapore night tour'),(31,'Old Changi ghost walk')]}
def items(c):
 cards=[]
 for idx,(i,n)in enumerate(choices[c],1):
  more=type(i)==str
  pos=int(i[1:])if more else i
  zone=c+('-more'if more else'')
  d=read(f'raw/public/{zone}.program.json')
  title,url=d['shows'][pos]
  assert '/activity/'in url and title
  cards.append(dict(code=f'{c}E{idx:02}',source='Klook',name=n,listing=title,url=url,listpage=d['source'],date=d['accessed'][:10],position=pos+1,sampling='City activity cards in display order. Kept adjacent cities as boundary checks and skipped transfers and ordinary museum or observation tickets. Ticket ratings are excluded.'))
 return cards
def freeze(cc):
 for c in cc:
  v=items(c)
  path=root/f'checks/{c}.E.check.json'
  if path.exists():assert v==read(path)
  else:write(path,v)
  print(c,len(v),'more',len([x for x in v if 'things-to-do' in x['listpage']]),flush=True)
if __name__=='__main__':freeze(sys.argv[1:]or names)
