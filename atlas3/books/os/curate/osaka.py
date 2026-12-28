def oo118():
 heads=article(118).xpath('//article//h2|//article//h3')
 out=[]
 for j in [3,6,12,15,17,19,24,29,32,35,39,40,42,43,45,46]:
  el=heads[j-1]
  name=string(el).split(" Russian and")[0]
  loc=string(el.xpath("following::p[1]")[0]).split("]",1)[-1].strip().split(", Chuo Ward")[0]
  if j in (42,43):loc="Sakaisuji-Hommachi area. Source repeats an address for two businesses"
  if j in (35,39):loc+=" · Verify individual unit"
  out.append((name,loc))
 G(118,"FFFEFF RFE FFR FFFF",out,take="Named shops, food and workshop profiles around Tanimachi 6-Chome",note="hakoYa offers bento-box workshops, and the glass studio requires direct booking. The article repeats two pairs of addresses, so check individual units.")
oo118()
G(128,"R","Fishing Eight|Bunbun (つり具のブンブン)",loc=["Hirano Ward flagship","LINKS UMEDA"],tier="Reference",take="Two clear city branches from an angling equipment guide")
G(134,"ESEE FSEE S","Legoland Discovery Center Osaka|The Osaka Kaiyukan Aquarium|Kids Plaza Osaka|Universal Studios Japan|Shinsaibashi Pokemon Café|Osaka Castle Park|Bornelund Asobi no Sekai|ATC Asobi Mare|Teamlab Botanical Garden",loc={7:"Grand Front Osaka",8:"ATC"},take="Family shortlist in the city, excluding Suita.",note="Verify age, booking and accompanying-child rules at play centres.")
G(140,"AARFR RFFS","Tenjinbashisuji shopping arcade|Tenma Ichiba|Tamade|BBQ Olive Chicken Cafe|Washita Shop|Recommend Retail Market|Il Sole Ten 3|Happy Camper Bagel|Osaka Tenmangu",loc=["Tenjinbashisuji"]*9,alt={2:"Tenma Ichiba · 天満市場"},take="Named stops on part one of a neighbourhood walk",note="The writer advises skipping generic chain takoyaki storefronts, and suggests a family-run stand whose name is unclear.")
G(146,"ESS FAR FFF EF","Hankai Tramway|Enmajizoson 閻魔地蔵|Sumiyoshi Angu|Hōrai Hanten Chinese Restaurant 蓬莱飯店|Anryu Shopping Arcade 安立商店街|Super Galaxy Bookstore 大ギンガ書房|Bento no Moriya 弁当のもりや|George’s Bar and Cafe|Tatton-Tei|Rockability|Cafe & Bar adagietto",loc=["Sumiyoshi Taisha toward Abikomichi","3-5-11 Higashikohama, Sumiyoshi","2-7-20 Sumie, Sumiyoshi","3-14-13 Sumie, Sumiyoshi","Anryu, Suminoe","3-6-29 Anryu, Suminoe","2-29-3 Shimizugaoka, Sumiyoshi","3-14-72 Shimizugaoka, Sumiyoshi","3-9-7 Anryu, Suminoe","2-1-23 Nishisuminoe, Suminoe","2-1-25 Nishisuminoe, Suminoe"],take="Named stops on the city section of the tram itinerary, excluding transport-only stops and the depot.")
M(152,"F",OOH,r="1-10",loc=ooad(152))
M(157,"FSES FS SFS",OOH,r="2 4 5 6 9 11 13 15 16",loc=ooad(157)[:3]+["Sawanocho area"]+ooad(157)[3:]+["Near Abiko Station, building exterior"],note="The Hosoe River is a restored walk. The author advises against wading. Shino Snack Mura is an exterior architecture stop.")
M(161,"FFE FFF RF",OOH,r="1-8",loc=ooad(161),note="Two spaces share a Kozu building. Verify programme and floor separately for each.")
M(165,"F",OOH,r="1-10",swap={7:"Yakiniku Gen"},loc=ooad(165),alt={7:"Yakiniku Gen · 焼肉三昧 玄"},note="Two entries have the same Shiokusa street address in the text. Verify units separately.")
G(172,"F",[x.split(" (")[0]for x in cc(172,OOH)[1:9]],alt={i:re.sub(r' \(19\d\d\)',"",x)for i,x in enumerate(cc(172,OOH)[1:9],1)},loc=ooad(172),take="Eight izakayas, opening years removed from headings.")
G(169,"RF SRFE SSSS FFAA A SS A F E A RF","Grand Front Osaka|Honolulu Coffee|Osaka Kaiyukan|Tempozan Marketplace|Naniwa Kuishinbo Yokocho|Tempozan Ferris Wheel|Shitennoji Temple|Tennoji Park|Tennoji Zoo|Abeno Harukas|Kyushu Danji|Café Swiss Gourmet|Namba|Shinsaibashi|Dotombori|Osaka Castle|Osaka Castle Park|Tsuruhashi|Sumibi-Yakiniku Ryu|Universal Studios Japan|Den Den Town|Namba Parks|Kobe Motomachi Doria",loc={2:"Grand Front Osaka South Building 7F",11:"Near Hankyu Umeda Station",12:"Swissotel Nankai Namba",19:"Near JR Tsuruhashi",23:"Namba Parks"},take="Principal three-day city route and specific dining recommendations, excluding individual theme park rides.",note="Older route, check restaurants before relying on addresses.")
