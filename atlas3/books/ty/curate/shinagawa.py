def Shina(i,c='S',route=False,sw={},lim=0,**kw):
 a=article(i)
 opts=[t.get('datetime')for t in a.xpath('//article//time')[:2]]
 h=[re.sub(r'^\d+\.\s*','',s).split(' ＜')[0]for s in cc(i,'//article//h2') if re.match(r'^\d+\.',s)]
 s=string(a.xpath('//article')[0])
 if route:
  vals=[(x,'東京都品川区周辺')for x in h]
 elif i==828:
  vals=list(zip(h,re.findall('東京都品川区[^ 、]{2,24}[0-9]',s)))
  assert len(vals)==len(h)
 else:
  ad=re.findall(r'(?:・?住所|所在地)\s*[:：]?\s*(.+?)(?= ・| 電話| 営業| ・?T[Ee]| 03-|／|$)',s)
  if i==816:ad[4]='大井町、東京都品川区 1-55-4'
  if i==944:ad=ad[:5]
  if i==973:sp=ad.pop(3)
  assert len(ad)==len(h),(i,h,ad)
  vals=[(re.findall('「([^」]+)」',t)[-1],b)for t,b in zip(h,ad)]
 if lim:vals=vals[:lim]
 vals=[(sw.get(j,n),ad)for j,(n,ad)in enumerate(vals,1)]
 if i==973:vals.insert(3,('spread it',sp))
 kw.setdefault('take','Numbered stops in the Shinagawa itinerary. Excludes related destinations outside the main route.' if route else 'Main profiles in the Shinagawa article.')
 G(i,c,vals,title=idx()[str(i)][6].split(' | ')[0],lang='ja',date=opts[1],changed=opts[0]if opts[0]!=opts[1]else '',**kw)
Shina(816,'R',note='Miniature Garden Cafe moved to Hatanodai in 2024. The supplied French pastry shop address for Oimachi omits the neighbourhood name.')
Shina(828,note='17 shrine addresses. Confirm current New Year events and opening times.')
Shina(839,'FFFRF',add='戸越銀座商店街|武蔵小山商店街パルム|中延商店街',addtypes='A',take='Five stops on three recommended shopping streets. Omits the temporary game.')
Shina(847,'SSFSFSR',note='Oimachi Tracks is a multi-use complex. Confirm individual opening days, especially for the Nikon Museum.')
Shina(855,'F',note='Five restaurant branches in Oimachi Tracks. Consider booking The Tailor Yard.')
Shina(917,'F',note='The featured Yura lunch is at branch 2. The article reports a different location for the original.')
Shina(937,'ERFRF',note='The reading lounge is open to visitors outside the hotel. Check current fees, access and seating.')
Shina(944,'F',by='安光あずみ、並木江梨加、梶原たくま、アベユヅキ',note='Addresses reflect August 2026. The move of Ogawa Shoten refers to the predecessor at the last café address.')
Shina(949,'AASSSSS',True,note='Stops 3 to 7 cover different sections of a larger waterfront park. Check path access and nature programmes.')
Shina(954,'S SSSS A SSS F S',True,add='高村看板ミュージアム',addtypes='S',take='Architecture walk and the signboard collection inside the neon company. Omitted the closed cracker shop in the sidebar.',note='Historic exteriors can be viewed from public space. Verify whether a visit to the signboard collection is available.')
Shina(959,'S',True,note='The university building is normally private. The itinerary mentions spring and autumn guided visits. Verify access in advance.')
Shina(964,'S',True,note='The main image at 品川寺 is private. The article highlights the temple bell and Jizo statue.')
Shina(969,'S',True,lim=5,take='First five sites on the Shinagawa to Meguro walk. Omits the Gajoen hotel grounds.',note='2018 route. Check construction and public access near the old well.')
Shina(973,'SSSFSS',take='Five parks and a recommended sandwich detour.',note='Access to the historical storehouse and tea room depends on special openings.')
Shina(976,'F',sw={3:'COFFEE & SWEETS AWAYA'},note='2022 cafés. Verify current evening service before travel.')
Shina(1018,'SSASSFE',True,sw={6:'お山の大将'},note='Evening racing dates vary. The article says the izakaya does not admit children.')
omit('905 928','Public article consists of an introduction and a map or images. No substantive list of named visitor stops in the text.')
