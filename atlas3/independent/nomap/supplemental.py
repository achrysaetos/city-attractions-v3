from decisions import *
sys.path.insert(0,str(root/'tools'))
from program import require

def map_source(c,key):
 if key.startswith('gsi-'):
  path=('raw/gsi/' if c=='ky' else 'independent/nomap/raw/gsi/')+key[4:]+'.json'
  d=source(path)
  assert len(d['rows'])==1
  r=d['rows'][0]
  assert '番' in r['properties']['title']
  lon,lat=r['geometry']['coordinates']
  return lat,lon,d['url'],path
 if key in ['n3900914870','n13961844401']:
  path='independent/nomap/gates.tsv'
  line=next(s.split('\t') for s in (root/path).read_text().splitlines()if s.split('\t')[1]==key)
  lat,lon=map(float,line[2:4])
  assert ('Daruma Jeans' in line[-1] and "'level': '4'" in line[-1])or 'turnstile' in line[-1]
 else:
  path=f'common/geo/{c}-poi.json'
  lat,lon=next(x[1:3]for x in source(path) if x[0]==key)
 return lat,lon,'https://www.openstreetmap.org/'+('way/'if key[0]=='w'else 'node/')+key[1:],path+' '+key
def record(c,i,k,key,label,addr,pin,visit,scope,extra=''):
 name,d,owner,r,n,z=require(c,i);assert name=='v'+k
 lat,lon,url,file=map_source(c,key)
 item=viator(name)
 assert (r,n)==(item['r'],item['v'])
 return register(c,'i'+str(i),item,'E',label,addr,lat,lon,url,pin,extra or item['url'],visit,f'raw/activities/{k}.json, '+file,scope)
def main():
 rows=[
 record('ky',4,'5580936P20','gsi-ky-enne','Vintage coin rings at ENNE Kyoto','Fukuya Building 1F, 628 Suiginyacho, Shimogyo-ku, Kyoto','The ground-floor studio faces the street at the published address.','Choose a vintage coin and shape it into a ring. The basic finish includes texture and polishing. Confirm the extra cost before adding engraving.','Single Kyoto workshop with its own product rating. The GSI record gives the exact street address.'),
 record('ty',41,'465886P57','w155260779','Vintage coin rings at ENNE Shinjuku','GS Plaza 2F, 7-7-24 Nishishinjuku, Shinjuku-ku, Tokyo','The class meets on the second floor of GS Plaza in Nishishinjuku.','Book the Shinjuku session for a guided workshop that includes one vintage coin and the tools to turn it into a ring.','The separate Tokyo-wide v465886P41 product offers four locations. Only the Shinjuku-specific rating is used here.'),
 record('ty',58,'249636P1','gsi-ty-kiba','Vintage kimono fitting in Kiba','6-8-6 Kiba, Koto-ku, Tokyo','Usual meeting point. When the Kiba shop is full, the operator may move the session to a second shop near Toyocho Station. Check your confirmation before setting out.','Choose a vintage kimono, have it fitted and learn to put it on. The obi is on loan. Ask about buying accessories before leaving.','Two possible venues. The GSI pin identifies only the advertised primary meeting point. No sewing lesson is promised.'),
 record('ty',60,'465886P48','n13961844401','Daruma Jeans customization in Harajuku','Harajuku TW Building 4F, 1-14 Jingumae, Shibuya-ku, Tokyo','The named fourth-floor shop on OpenStreetMap matches the building and floor in the program listing.','Choose the jeans cut and customize the patch, rivets and button. Check available sizes before booking the fourth-floor workshop.','The recorded activity has one named address. GSI supplied only a district centroid, so the shop node provides the pin.'),
 record('ty',63,'5499744P11','w175536572','Game Boy workshop at Pixel Lab Tokyo','Rensei Park, 6-11-19 Sotokanda, Chiyoda-ku, Tokyo','Meet the guide at Rensei Park. The pin marks the rendezvous. Follow the booking instructions for the workshop itself.','Choose a console model and ask what hardware to bring. The listing gives conflicting instructions on whether the console is included. Game cartridges are excluded.','Meeting point only. The product overview says to bring a console while the inclusions say the console is supplied. Verify before promising equipment.'),
 record('ty',64,'420954P1','gsi-ty-baba','Ramen chef workshop at Baba Ramen','Megurodori Phil Park 2F, 4-10-3 Meguro, Meguro-ku, Tokyo','The operator and the exact class listing both give this address for the current kitchen. Enter by the stairs to the second floor.','Allow about 15 to 20 minutes on foot from Meguro Station. Ask ahead about dietary requirements and plan for stairs. The class covers broth and handmade noodles.','The former Minamiaoyama venue score is excluded. The class rating belongs to the repeatable product with a current address. See japan/public/b6d9d948b60eb7133a8e.html.gz dated 27 December 2026.','https://www.babaramen.com/'),
 record('ty',65,'105496P1','n3900914870','West Tokyo cycling and food tour','JR Koenji Station, 4-48-2 Koenjiminami, Suginami-ku, Tokyo','Meet just outside the JR ticket gates inside Koenji Station. Both street exits are separate from this meeting point.','Leave the ticket gates and wait in the station concourse. The ride follows neighborhood streets and riverside paths with stops for street snacks and lunch.','Exact published meeting point. The mapped turnstile lies inside the station between the signed exits at n3900914886 and n3900914890.'),
 record('ty',66,'467216P1','gsi-ty-washi','Watashino washi papermaking','1-32-11 Asakusa 2F, Taito-ku, Tokyo','The studio is upstairs in the white corner building at 1-32-11 Asakusa.','Head to the second floor for the small studio’s hands-on papermaking session. The workshop supplies aprons.','There is a single named studio and a precise GSI street address match.')]
 save('supplemental.tsv',(base/'pins.tsv').read_text().splitlines()[0].split('\t'),rows)
if __name__=='__main__':main()
