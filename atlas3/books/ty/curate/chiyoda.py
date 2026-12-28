def sd(i,c,r='',sw={},detail={},**kw):
 a=article(i)
 out=[]
 for j,v in enumerate(a.xpath('//section[.//h3[contains(@class,"ttl_pin")]]'),1):
  if r and str(j) not in ids(r):continue
  ad=next(iter([string(t) for t in v.xpath('.//tr[contains(.,"Address")]/td[last()]')]),'')
  nm=string(v.xpath('.//h3[contains(@class,"ttl_pin")]/span')[0])
  out.append((sw.get(j,nm),detail.get(j,ad)))
 kw.setdefault('title',idx()[str(i)][6].split('|')[0].strip())
 kw.setdefault('take','Featured places on the Chiyoda route. Excludes accommodation and links to other articles.')
 G(i,c,out,**kw)
sd(574,'EERE RFR SF',detail={6:'Shin-Otemach Bldg., Otemachi Station',7:'Kioicho'},add=[('MARUNOUCHI BASE','Marunouchi Terrace'),('THE UPPER','Marunouchi Terrace'),('La Maison Kioi','Akasaka Prince Classic House'),('Bar Napoleon','Akasaka Prince Classic House')],addtypes='F',take='Nine main nightlife sites and selected dining venues inside them.',note='Verify the exact Ninja Tokyo building before booking. The club MOGRA is in Taito and the bouldering gym is in Bunkyo.')
sd(590,'S SFSS SS',detail={2:'Marunouchi',7:'Japanese garden, 4-1 Kioicho'},note='Film locations. The police headquarters and private club are exterior views. The hotel entry concerns its garden.')
sd(604,'SSSF SRS',detail={2:'Kanda River, Ochanomizu',7:'Kitanomaru'},add='TERRACE TABLE',addtypes='F',take='Location walk plus the named food court.',note='The Science Museum rooftop is off limits. The meeting house is an exterior stop.')
sd(616,'F',detail={5:'Nagatacho'},add='Kokyo Gaien National Garden|Kitanomaru Garden|East Gardens of the Imperial Palace|Hibiyakoen|Diet Building front garden|Sotobori Park',addtypes='S',take='Six takeaway shops and six featured nearby walks or parks.',note='Check entrance days, food policies and drinking restrictions at the gardens.')
sd(628,'S',note='Several historical residences no longer stand. Check whether a particular stop is a marker, a bridge or publicly accessible grounds.')
sd(638,'RFF FES','1 3-7',sw={4:'Lobby Lounge'},detail={4:'The Tokyo Station Hotel, 1-9-1 Marunouchi'},note='Omits two hotel stays and an expired package. Confirm tea reservations, museum opening slots and theatre times.')
sd(648,'FFRR AA',sw={1:'FOSSE',2:'PATIO'},detail={1:'Arcadia Ichigaya Shigaku Kaikan 2F',2:'Hotel Grand Arc Hanzomon 1F'},add=[('CACAO SAMPA','Marunouchi Brick Square, verify spelling'),('ECHIRE MAISON DU BEURRE','Marunouchi Brick Square'),('Ichigokan Square','Marunouchi Brick Square'),('YEBRA','Tokyo Torch Terrace'),('TATA BAR RESTAURANT CAFÉ','Tokyo Torch Terrace'),('Ginza Chuo-dori Ave.','Ginza'),('Yakikai Akoya Hibiya','Hibiya Okuroji'),('Hie-Jinja Shrine','Nagatacho')],addtypes='RRS FF A F S',take='Public dining, shopping and viewing locations from a 2024 festival article. Excludes expired events and lodging.',note='Check current businesses, street access, festival routes and photography restrictions.')
sd(658,'S','1-5 8',take='Six Chiyoda sites in the Shibusawa history route. Excludes the old theatre and lodging.',note='2021 historical context. Confirm construction boundaries and museum access. The chamber of commerce and museum share a building.')
