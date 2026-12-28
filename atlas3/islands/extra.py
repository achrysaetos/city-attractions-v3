from extract import *
us=[]
for c in ta:
 x=json.load(open('../screen/'+c+'.json'))
 ta_prev={int(m.group(1)) if m.group(1) else 0 for d in x for o in d['obs'] if (m:=re.search('Attractions-g'+ta[c][0]+r'-Activities(?:-oa(\d+))?-',o.get('listpage','')))}
 us += [listpage(c,'oa'+str(i)) for i in sorted(set(range(0,390,30))-ta_prev)]
 us += [listpage(c,s) for s in ['c47-t19','c47-t10','c57-t70','c57-t68','c61-t52','c26-t147','c26-t149','c26-t148','c26-t145','c26-t146','c49','c20','c55','c59','c61','c42-t233','c36-t113','c41-t203','c20-t99','c47-t17','c47-t163','c47-t39']]
 us += [o['url'] for o in json.load(open(c+'.ta.json')) if o['key'].startswith('p') and o['r']>=4.7 and o['v']>={'sg':297,'tw':330,'hk':165}[c] and re.search('food|hawker|cook|craft|bike|perfume|market|tasting|fishing|caged',o['name'],re.I)]
us+=[r[1] for r in csv.reader(open('hk.travel.tsv'),delimiter='\t') if '/neighbourhoods/' in r[1] or 'unique-finds' in r[1]]
us+=[u for t,u in links('https://www.gohk.gov.hk/en/index.php') if '/districts/' in u and u.endswith('.php')]
us+=[r[2] for r in csv.reader(open('tw.travel.tsv'),delimiter='\t') if re.search('market|street|tea |tea$|lane|shop|theater|theatre|operation|craft|night | Beitou|Hot Spring|bath|wharf|paper|ceramics|indigenous|Kuo Yuan|temporarily|Maokong|astronom|National |Bangka|concert',r[1],re.I) and not re.search('Yingge|Bali |Tamsui|Shenkeng|Jinshan|Jingtong|Sanxia|Pingxi|Shihfen|Ceramics Old|Shihsan|Jiufen',r[1],re.I)]
us += ['https://www.discoverhongkong.com/eng/'+s+'.html' for s in ['culture','outdoors','culture/heritage','top-picks','outdoors/hiking','culture/history','arts','top-attractions','theme-parks-and-entertainment']]
us += ['https://www.nparks.gov.sg/visit/parks/park-detail/'+p for p in ['east-coast-park','sungei-buloh-wetland-reserve','labrador-nature-reserve','bukit-timah-nature-reserve','central-catchment-nature-reserve','henderson-waves','coney-island-park','sembawang-hot-spring-park','the-rail-corridor','southern-ridges','fort-canning-park','punggol-waterway-park','dairy-farm-nature-park','bukit-batok-town-park','mount-faber-park','hortpark','bishan-ang-mo-kio-park','pasir-ris-park','hindhede-nature-park','kent-ridge-park','changi-beach-park','pulau-ubin','changi-point-coastal-walk']]
write_urls('guides3.txt',us)
