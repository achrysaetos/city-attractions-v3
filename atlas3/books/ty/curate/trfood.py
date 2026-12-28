# The cuisine indexes reuse many neighbourhood capsules. Keep those as references.
tdetail={
462:dict(loc={9:'KITTE 6F, Tokyo Station',10:'Marunouchi'}),
463:dict(r='1-6',loc={3:'Kagurazaka',4:'Akasaka',5:'Aoyama',6:'Akasaka'},note='Shiba Tofuya Ukai withheld due to closure risk. Verify all reservations.'),
464:dict(note='The last two choices are the author’s okonomiyaki alternatives.'),
465:dict(loc={8:'Tokyo Station',9:'Tokyo Ramen Street, Tokyo Station',10:'Tokyo Ramen Street, Tokyo Station'}),
468:dict(loc={6:'Marunouchi',12:'Imperial Palace district'},note='The Roppongi Jiro branch is distinct from the Ginza counter. Confirm reservation channels.'),
469:dict(loc=['Yaechika under the Yaesu side of Tokyo Station']*2+['Marunouchi House, Shin-Marunouchi Building 7F'],take='All three detailed sushi profiles.'),
470:dict(loc={4:'Kagurazaka'}),
471:dict(loc={3:'Takashimaya Times Square, Shinjuku'}),
473:dict(note='Verify current branches and schedules. Asakusa Beer Kobo is the newer name given for Campion Ale.'),
474:dict(loc={1:'Kagurazaka'}),
475:dict(loc={2:'Toranomon Hills, Shinbashi area'}),
476:dict(loc={3:'Shinjuku, Omoide Yokocho'}),
477:dict(r='1-5 8',note='Overlapping vegan and vegetarian sections consolidated. Shiba Tofuya Ukai withheld for closure risk. Confirm dietary requirements before ordering.'),
478:dict(loc={1:'Takashimaya Times Square, Shinjuku'}),
479:dict(loc={5:'Kagurazaka'})}
for i in range(461,480):
 kw=tdetail.get(i,{})
 if i not in (462,464,469,473):
  kw.update(tier='Reference',take='Cuisine roundup. Shares selections and descriptions with district pages. No separate support.')
 tr(i,**kw)
G(531,'S','Idemitsu Museum of Arts',loc={1:'東京都千代田区丸の内3-1-1 帝劇ビル9F'},tier='Reference',note='Historical address only. This entry does not settle current access following redevelopment.')
