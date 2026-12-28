"""Independent checks on unlocated listings. Read-only with respect to atlas inputs."""
from pathlib import Path
import json, csv, sys, re, gzip
from urllib.parse import unquote
base=Path(__file__).resolve().parent
root=base.parents[1]
sys.path.insert(0,str(root))
from common.rule import evaluate
def source(path):return json.loads((root/path).read_text())
def venue(c,k):return next(r for r in source(f'candidate/{c}.json') if r['key']==k)
def activity(c,k):return next(r for r in source(f'japan/{c}.indexes.json') if r['key']==k)
def viator(k):
 d=source('raw/activities/'+k[1:]+'.json')
 n=int(re.search(r'([0-9,]+) [Rr]eviews?',d['top'])[1].replace(',',''))
 assert len(set(d['decimals']))==1 and n==d['marks'][0][2]['reviewCount'] and d['url'].endswith(k[1:])
 return dict(key=k,name=d['name'],r=float(d['decimals'][0]),v=n,source='Viator · program',url=d['url'],listpage=d['url'],date=d['accessed'][:10])
def page(k):return source('raw/visit/'+k+'.json')
def save(file,headers,rows):
 with (base/file).open('w',encoding='utf8',newline='')as f:
  w=csv.writer(f,delimiter='\t',lineterminator='\n')
  w.writerow(headers)
  for r in rows:
   assert len(r)==len(headers) and not any(re.search(r'[\t\r\n]',str(s)) for s in r)
   w.writerow(r)
def register(c,k,a,g,name,address,lat,lon,proof,pintext,access,visit,sourcefiles,scope):
 pair=a.get('obs',[a])[0]
 b=evaluate(c,g,[pair])
 assert b['band']
 return [c,k,pair['key'],g,b['band'],pair['r'],pair['v'],pair['date'],pair['source'],pair['name'],pair['url'],pair.get('listpage',pair['url']),name,address,'%.7f'%lat,'%.7f'%lon,proof,pintext,access,visit,sourcefiles,scope]
def primary():
 rows=[]
 bac=viator('v5524798P22')
 anchor=venue('os','d13563408')
 assert '富士ビル南船場' in anchor['addr'] and 'BAC Osaka Minamisemba Fuji' in source('raw/activities/5524798P22.json')['frompage']
 assert 'above the onigiri shop' in page('nmBAC')['words']
 rows.append(register('os','t34327213',bac,'E','Knife sharpening and engraving at BAC Osaka','Minamisenba Fuji Building 2F, 3-5-28 Minamisenba, Chuo-ku, Osaka',anchor['lat'],anchor['lon'],anchor['proof'],'The class meets one floor above the onigiri shop at this address. Look for the second floor of the Minamisenba Fuji Building.','https://bub-activitycenter.com/osaka/','From Shinsaibashi Station Exit 1 head for Minamisenba 3-chome. Choose the sharpening and engraving class. A small knife is included and larger sizes cost extra.','raw/activities/5524798P22.json, raw/visit/nmBAC.json, candidate/os.json d13563408 and t27199103','Only the named program is rated. BAC Osaka has several classes. The floor below supplies the pin only.'))
 ct=source('../atlas2/raw/ct/os/s026.json')
 listing=next(r for r in ct['rows'] if r['poiId']==149913511)
 xy=listing['coordinate']
 assert xy['coordinateType']=='WGS84' and '1-9 Soemoncho' in page('nmKawaiiAddr')['words']
 rows.append(register('os','t27532084',venue('os','t27532084'),'E','Kawaii Osaka kimono rental','1-9 Soemoncho, Chuo-ku, Osaka',xy['latitude'],xy['longitude'],listing['detailUrl'],'The pin marks the Dotonbori shop in Soemoncho. The shop lists separate Tokyo and Sapporo branches.','https://kawaii-osaka.jp/storeinfo','Choose a 90-minute rental for the nearby Dotonbori lanes or a day rental for a longer outing. Check the return time and year-end closures.','../atlas2/raw/ct/os/s026.json from '+ct['url']+', raw/visit/nmKawaiiAddr.json, raw/visit/nmKawaii.json from https://kawaii-osaka.jp/','The review pair belongs to the named Dotonbori venue. It covers the shop and rentals as a whole, without distinguishing rental durations. Ctrip supplies coordinates only.'))
 poi=next(x for x in source('common/geo/ky-poi.json')if x[0]=='w205862886')
 assert poi[3]=='タカセビル' and 'Takase Building 5F' in page('nmDaimyo')['words'] and 'war fan' in page('nmKyArmour')['words']
 s=unquote(gzip.open(root/'japan/public/4ccd618a82e21c37365b.html.gz','rt').read()).replace('\\','')
 i=s.index('detailId":34045272')
 assert all(t in s[i-5000:i+1200] for t in ('By KYOTO SAMURAI WALK','d34033393','Sanjo Riverbank','calligraphy war fan'))
 rows.append(register('ky','t34045272',activity('ky','p34033393'),'E','Samurai armour walk at Sanjo','Takase Building 5F, Kiyamachi near Sanjo, Nakagyo-ku, Kyoto',poi[1],poi[2],'https://www.openstreetmap.org/way/205862886','The pin marks the Takase Building near Sanjo. Find the fifth-floor studio and check your booking for the meeting instructions.','https://www.kyoto-samurai.com/samurai-armor-photoshoot/','Write on a war fan, get fitted for heavy armour and try matcha before walking to the Kamo riverbank for photos. Allow about 90 minutes.','japan/ky.indexes.json p34033393, japan/public/4ccd618a82e21c37365b.html.gz, raw/visit/nmDaimyo.json, raw/visit/nmKyArmour.json from https://samuraiexperiencekyoto.com/samurai-armor-experience-kyoto/ and common/geo/ky-poi.json w205862886','Tripadvisor’s card names the provider and the exact programme with a personalized fan, armour fitting, matcha and photos on the Sanjo riverbank. Two travel guide pages match this itinerary and one names Daimyo. Confirm the meeting place from the booking.'))
 save('pins.tsv','city lead key category band stars reviews date source rated_name rating_url rating_list label address lat lon pin_url pin_note location_url visit_note source_files scope'.split(),rows)
if __name__=='__main__':primary()
