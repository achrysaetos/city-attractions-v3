for n,g in GUIDES.items():
 if g['published'] and g['modified'] and g['published']>g['modified']:g['modified']=''
 if g['publisher']=='GO TOKYO':g['kind']='Official metropolitan visitor service'
 if g['publisher']=='Japan National Tourism Organization':g['kind']='Official national visitor service'
 if g['publisher']=='Tokyo Islands Navi':g['publisher']='東京アイランドドットコム'
 if g['publisher']=='東京アイランドドットコム':
  for m in LEADS:
   if m['guide']==g['guide']:m['publisher']=g['publisher']
# Final checks are applied across all publishers after the individual article files.
downgrade={
 '659':'One of the two park names is confined to a photo caption. Keep the route for context.',
 '551':'All seven retained listings recur in G325 with extensive matching passages.',
 '646':'All four selections recur across G347, G439 and G920 with extensive matching passages.',
 '756':'Considerable reuse across G439, G755 and G770. Preserved as a specialist soba reference.',
 '759':'All four stops are also in G441. Kept for context on individual chicken restaurants.',
 '588':'Four of the six museum entries repeat G165. Retained for the other collections and the dated police museum move.',
 '921':'The local association also promotes its own joint souvenir initiative in this piece. The drama display sponsor is identified separately.'
}
for n,reason in downgrade.items():
 g=GUIDES[n]
 g['layer']='Reference'
 g['coverage']=g['coverage'].rstrip('.')+'. '+reason
 for m in LEADS:
  if m['guide']==g['guide']:m['layer']='Reference'
for g in GUIDES.values():
 if g['publisher']=='hikingtokyo.com':
  g['publisher']='Hiking Around Tokyo'
  for m in LEADS:
   if m['guide']==g['guide']:m['publisher']=g['publisher']
# Distinguish a single location from a multi-branch brand. Districts here come from
# the article itself, including the article heading or subhead for area guides.
areas={
 17:'Shimbashi',19:'Shibuya',20:'Shibamata',26:'Takeshiba',27:'Harajuku',31:'Omotesando',35:'Akihabara',39:'Ikebukuro',47:'Shinjuku',55:'Daikanyama',56:'Nihonbashi',59:'Akihabara',62:'Nakano',73:'Shimokitazawa',75:'Minami Machida',78:'Toyosu',79:'Roppongi area',86:'Tama Center',93:'Ginza',94:'Futako Tamagawa',165:'Nakano',168:'Shibuya',174:'Roppongi area',188:'Akihabara',191:'Ginza',192:'Kiyosumi Shirakawa',194:'Nihonbashi',197:'Marunouchi',206:'Ikebukuro',209:'Ryogoku',214:'JR Ueno Station',218:'Harajuku and Omotesando',220:'Daikanyama',223:'Roppongi area',228:'Kichijoji',229:'Omotesando',234:'Tennozu Isle',318:'Shibuya',334:'Tachikawa',339:'Asakusa',357:'Akihabara',365:'Odaiba',372:'Roppongi area',396:'Shibuya',400:'Roppongi',401:'Roppongi area',404:'Odaiba',582:'Ueno Station',609:'Ueno and Okachimachi',621:'Ginza',635:'Shibuya',645:'Daikanyama',647:'Ikebukuro',688:'Ginza',692:'Musashi Koyama',906:'Ikebukuro',991:'Yebisu Garden Place'
}
perplace={
 58:{15:'Shinagawa City',16:'Oimachi'},67:{3:'Tokyo Skytree Town'},83:{8:'Tokyo Skytree Town',10:'Ikebukuro',39:'Shibuya',43:'Roppongi',44:'Roppongi area'},
 88:{6:'Ginza',26:'Omotesando'},89:{6:'Tokyo Station',8:'Yaesu',9:'Tokyo Station',10:'Marunouchi',11:'Marunouchi',13:'Marunouchi',16:'First Avenue Tokyo Station'},
 126:{20:'Tokyo Skytree Town'},132:{12:'Shiodome',13:'Shiodome'},147:{13:'Ikebukuro',19:'Tokyo Skytree Town',21:'Roppongi',22:'Roppongi area'},
 149:{7:'Multiple branches',11:'Near Kissmet, Koenji'},164:{3:'Nakano',10:'Omotesando',11:'Roppongi',13:'Shiodome',37:'Toyosu',**{x:'Aoyama, between Omotesando Crossing and Nezu Museum'for x in range(38,45)}},
 172:{6:'Multiple Tokyo branches',11:'Daikanyama'},181:{10:'Shiba'},
 188:{13:'Akihabara Radio Kaikan',14:'Akihabara Radio Kaikan',15:'Akihabara Radio Kaikan'},
 191:{14:'Ginza Six',15:'Marronnier Gate Ginza 1',16:'Marronnier Gate Ginza 2'},
 195:{7:'Ginza',8:'Nihonbashi',9:'Ikebukuro',10:'Ikebukuro',11:'Ginza'},197:{12:'Marunouchi Oazo'},206:{11:'Ikebukuro Station, east exit'},
 221:{10:'Ariake',14:'DiverCity Tokyo Plaza'},282:{17:'Ginza',20:'Ginza',37:'Nakano',49:'Shibuya',52:'Ginza',53:'Azabudai'},
 319:{25:'Nihonbashi',32:'Tokyo Station, Yaesu side'},332:{5:'Multiple Tokyo branches'},345:{15:'Akihabara',18:'Nakano'},
 360:{1:'Ginza',2:'Nihombashi',3:'Tokyo Station',4:'Ginza',5:'Ginza',6:'Ginza',7:'Ginza',9:'Hibiya',17:'Ikebukuro',18:'Ikebukuro',19:'Ikebukuro',20:'Ikebukuro',21:'Shibuya',22:'Shibuya',23:'Shibuya',24:'Harajuku',25:'Roppongi',27:'Odaiba',28:'Odaiba',29:'Odaiba',30:'Toyosu',31:'Ueno',32:'Ueno',33:'Tokyo Skytree Town',34:'Tama Minami-Osawa',35:'Kichijoji'},
 434:{14:'Marunouchi',16:'Ebisu Garden Place'},604:{8:'Terrace Square 2F'},609:{20:'Ameyoko',23:'In front of Ueno Station',26:'Ueno Onshi Park',28:'Inside Ueno Station',29:'Ueno Station'},610:{3:'Harajuku',4:'Minami Aoyama',13:'Omotesando'},
 621:{2:'Hibiya',5:'Yurakucho',6:'Yurakucho'},680:{13:'Roppongi Hills'},688:{20:'Yurakucho'},697:{23:'Harajuku',26:'Ginza Namiki'}
}
for m in LEADS:
 if m['layer']!='Guide'or m['topic']not in 'FR'or m['detail']:continue
 gnum,pnum=map(int,m['mention'][1:].split('.'))
 district=perplace.get(gnum,{}).get(pnum,areas.get(gnum,''))
 if gnum==183:district=m['sourceName'].rsplit(', ',1)[-1]
 if district:m['detail']=district
