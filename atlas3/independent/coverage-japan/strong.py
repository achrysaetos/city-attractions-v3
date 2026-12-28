"""Build proposed Kyoto source additions without modifying any city records."""
from pathlib import Path
import sys,os,csv,json,base64,re,gzip
from lxml import html
B=Path(__file__).resolve().parent
os.chdir(B.parents[1])
sys.path[:0]=['.','tools']
from remainder import older
def ftid(pid):
    # Standard URL-safe Base64 representation of a public map feature identifier.
    b=base64.urlsafe_b64decode(pid+'==')
    assert len(b)==20 and b[:3]==b'\x0a\x12\x09' and b[11]==17
    return f'{int.from_bytes(b[3:11],"little"):#x}:{int.from_bytes(b[12:20],"little"):#x}'
def doc(path):
    return html.fromstring(gzip.open(path,'rt').read())
def save_tsv(n,data):
    with open(B/n,'w',encoding='utf8')as f:
        for fields in data:
            assert not any('\t'in str(s)or'\n'in str(s)for s in fields)
            f.write('\t'.join(map(str,fields))+'\n')
def readguide(c,k):
    with open('books/'+c+'/work/guides.csv',encoding='utf-8-sig')as f:
        return next(m for m in csv.DictReader(f)if m['guide']==k)
G592=readguide('ky','G592')
G480=readguide('ky','G480')
G396=readguide('ky','G396')
G354=readguide('ky','G354')
inputs=[
 ('d2390322','t3752642','手打うどん けんどん屋','41 Fukakusa Ichinotsubocho, Pearl Heights Inari 1F, Fushimi-ku, Kyoto','https://kendonya.com/en/',B/'witness/downloads/a40e691435b2.html.gz','https://kendonya.com/en/','The restaurant’s map link names Kendonya at Pearl Heights and carries the directory’s exact map identifier. The original Tripadvisor pin lies within 10 m.'),
 ('d5645065','d5645065','喫茶チロル','539-3 Monzencho, Nakagyo-ku, Kyoto','https://tyrol.favy.jp/',Path('books/ky/downloads/'+G592['localPageKey']+'.html.gz'),G592['url'],'The Hanako address link at 539-3 Monzencho carries the directory’s exact map identifier. OpenStreetMap café node 13108374327 is within 7 m. The Favy shop page agrees on the address and phone number.')]
out=[];pins=[];verify=[]
for key,joint,native,addr,website,src,url,why in inputs:
    r=next(x for x in older('ky')if x['key']==key)
    mid=ftid(r['placeid'])
    link=next(v for v in doc(src).xpath('//a/@href') if mid in v)
    m=re.search(r'!3d([0-9.]+)!4d([0-9.]+)',link)
    lat,lon=map(float,m.groups())
    r.update(native=native,joint=joint,kind='d',cat=[r['cat']],source='Google via Top-Rated.Online',addr=addr,lat=lat,lon=lon,website=website,closed=False,status='Directory listing')
    out.append(r)
    pins.append([joint,lat,lon,url,why])
    verify.append([key,joint,r['placeid'],mid,lat,lon,url,link])
(B/'ky.add.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
save_tsv('ky.pins.tsv',pins)
save_tsv('ky.identity.tsv',verify)
save_tsv('ky.discovery.tsv',[
 ['F','Tonkatsu Ichiban Kyoto','https://tonkatsuichiban.com/','2026-12-28','The original Kyoto cutlet kitchen at 403 Teppocho traces its recipe to 1960. The cooks blend two sizes of fresh crumb and simmer the demi-glace for seven to ten days. The featured pork changes every month or two. No seat bookings. The thin cutlet bowl uses a separate Worcestershire sauce.','d6066412'],
 ['F','Kendonya','https://kendonya.com/en/','2026-12-28','The house displays shortened hours of 11 to 3 and takes no reservations. The winter menu includes kitsune ankake udon with sweet fried tofu. The standard A set pairs udon with a small chicken and egg rice bowl. The address, phone and map link match the Fushimi shop.','t3752642'],
 ['F','Kendonya',G396['url'],'2026-12-27','The reporter describes watching noodles cut by the entrance and cooked in a large pressure vessel. Grated ginger and sweet fried tofu top the winter bowl. Use the operator’s current lunch hours.','t3752642'],
 ['F','Kendonya',G354['url'],'2026-12-27','This Fushimi Inari guide identifies the same hand-cut pressure-cooked noodles and light Kansai broth and links to the shop.','t3752642'],
 ['F','Kissa Tyrol',G480['url'],'2026-12-27','The café dates to 1968. Its fried-egg breakfast curry has a sauce prepared over three days with Awaji onions and beef.','d5645065'],
 ['F','Kissa Tyrol',G592['url'],'2026-12-27','The October feature describes the thick pork cutlet curry, identifies 539-3 Monzencho, and links to the matching map feature.','d5645065'],
 ['F','Kissa Tyrol','https://tyrol.favy.jp/','2026-12-28','The shop lists fried egg curry, pork cutlet curry and coffee at 539-3 Monzencho. Open 8 to 4 with Sundays and public holidays off.','d5645065'],
 ['F','Kissa Tyrol','https://tyrol.favy.jp/notices/113655','2026-12-28','The shop announces a New Year break from December 30 through January 4.','d5645065']])
save_tsv('ky.proposals.tsv',[
 ['d6066412','F','21','Tonkatsu Ichiban Kyoto','とんかつ一番 京都店','Pork cutlet and demi-glace','Two sizes of fresh breadcrumb give the lard-fried cutlet a thin crust. The cooks simmer the demi-glace for seven to ten days.','At the Kyoto shop ask for the featured pork and try it with salt before adding the sauce. Seats are first come, first served.','https://tonkatsuichiban.com/','The earlier comparison preferred Katsukura, since removed. The rotating pork and slow sauce give Ichiban a specific purpose distinct from that chain’s sesame ritual.'],
 ['t3752642','F','21','Kendonya','手打うどん けんどん屋','Hand-cut udon','A large pressure cooker gives these unusually thick Kyoto noodles a smooth surface and firm bite. The cutting bench is by the entrance.','Go for lunch near Fushimi Inari. In winter try kitsune ankake with sweet fried tofu and ginger. The standard A set adds a small chicken and egg rice bowl.','https://kendonya.com/en/','The overlooked directory rating now pairs with the existing address. Two guides identify a distinctive noodle method and a winter dish unlike the curry udon and condiment sets elsewhere in Kyoto.'],
 ['d5645065','F','21','Kissa Tyrol','喫茶チロル','Breakfast curry','This 1968 coffeehouse near Nijo Castle makes its curry over three days with beef and onions from Awaji Island.','Order curry with a fried egg for breakfast or choose the pork cutlet version at lunch. Closed Sundays and public holidays.','https://tyrol.favy.jp/','The directory label matches the exact address link in Hanako. Savoury curry from breakfast onward gives a different reason to stop from the other Kyoto coffeehouse visits.']])
