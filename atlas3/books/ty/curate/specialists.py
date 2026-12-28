for h_i,h_cat,h_note in [
 (517,'AASS','Otemachi blossom walks. Confirm opening dates and access to the East Gardens.'),
 (539,'AASSSSSA','Otsuka and Arakawa tram blossom stops. Check garden admission and observe street safety at bridge viewpoints.'),
 (560,'ASSAA','Akasaka blossom walks. The mixed-use complexes are recommended for the surrounding avenues and grounds.'),
 (577,'F','Four Edo food traditions in Asakusa. Confirm advance booking at 浅草 ひら山 and the cash-only policy at 二天門やぶ.'),
 (593,'F','Asakusa takeaway choices. Earlier arrival or reservations suggested for limited items.'),
 (786,'F','Asakusa bakeries. Confirm opening days and sellouts.')
]:
 t=string(article(h_i))
 dates={k:d.replace('/','-') for k,d in re.findall(r'記事(公開|更新)日：(\d{4}/\d\d/\d\d)',t)}
 names=[re.sub('（[ぁ-ん]+）','',re.sub('^\\d+ ','',h)) for h in cc(h_i,'//h2')if re.match('^\\d+ ',h)]
 adr=re.findall(r'東京都[一-龥]{1,6}区[^。]{0,39}? (?=MAP)',t)
 assert len(names)==len(adr)
 G(h_i,h_cat,names,loc=adr,title=cc(h_i,'//h1')[-1],lang='ja',date=dates['公開'],changed=dates.get('更新',''),kind='Hotel group travel editorial',take='Numbered recommendations from the hotel group’s neighbourhood guide. Omits the group’s own accommodation and sales links.',note=h_note)
nav=[tuple(string(c)for c in v.xpath('./td')[:2])for v in article(782).xpath('//tr')[-16:]]
assert nav[0][0]=='Ginza Kagari'
nav[8]=('Ginza Kamo Soba Kyudaime Keisuke',nav[8][1])
G(782,'F',nav,alt={2:'むぎとオリーブ 銀座',9:'Ginza Kamo Soba Kyudaime Keisuke',16:'T’s Tantan Gransta Tokyo'},take='All sixteen entries in the December 2026 ramen and dietary options table. The longer restaurant heading clarifies the ninth name. Excludes interleaved hotel cards.',note='Confirm reservation and walk-in hours at Hachigo, exact ticket-gate access at Tokyo Station and individual dietary requirements. The last two entries include broader plant-based options.')
