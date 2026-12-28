from intelligence import *
from public import normalize
p={r[0]:r for r in rows('hk.picks.tsv')}
def edit(k,a=None,b=None,name=None,alias=None,tag=None,url=None):
 r=p[k]
 for n,t in [(6,a),(7,b),(3,name),(4,alias),(5,tag),(8,url)]:
  if t:r[n]=t
edit('w121642','A white BAPE streetwear flagship and luxury shopfronts fill a terraced complex around the old marine police headquarters and signal tower.','Enter from Canton Road to browse the lower arcades, then climb the steps for a closer look at the tower and the old stables.',alias='1881 前水警總部')
edit('d14655329','Beginners can learn to catch live prawns in an indoor pool on the sixth floor of an industrial building and have the catch cooked on site.','Confirm a session at room 616 in the Elite Industrial Centre, 883 Cheung Sha Wan Road, and ask about salt grilling.',name='Shrimp Fishing King, Lai Chi Kok')
edit('w4788368',alias='錫記雲吞麵食')
edit('w8602838',tag='Local flavour cocktails')
edit('w549952',b='Head for the weather exhibits and check maintenance notices as the multistorey Energy Machine has closed temporarily.')
edit('w5145506',alias='千島湖清景台')
edit('w1255668',b='Reserve at shop 5, 59–99 Shau Kei Wan Main Street East, and ask about the day’s catch before choosing the seafood.')
edit('w1081425','This Sheung Wan café serves coffee in patterned Chinese cups amid the antiques stalls of Upper Lascar Row.','Find the Cat Street branch and try the latte sweetened with longan honey.')
edit('w6592223',b='Experienced hikers can walk the first stage in reverse from Tai Tam Reservoir Road toward Stanley Gap, carrying water for steep, exposed stairs.')
edit('w1725900',b='Take the Ma On Shan Country Trail to the plateau lookout and bring water and sun protection for the exposed climb.')
edit('w121642',alias='1881 Heritage 前水警總部')
edit('w38678',b='Choose a clear, dry day, allow time for the steep climb from Sha Tin Pass and keep well back from the cliff edge.')
edit('w1518906','Several waterfalls cut through dense forest below Tai Mo Shan, including the 35-metre drop of Main Fall.')
edit('w1081127','The Four Seasons keeps a cellar of French artisan cheeses to follow dishes such as king crab in shellfish jelly with caviar.')
edit('w1082023',b='Try for a counter seat at 317–321 Des Voeux Road Central and order squid and mussel croquettes before the beef rib paella.')
edit('w121635','Cane-backed pews sit beneath stained glass in an 1840s Gothic Revival church adapted to the tropical heat.')
edit('t10519576',url='https://hongkongfreetours.com/')
for k,r in p.items():
 if r[-1]!='-':
  r[-1]=normalize(r[-1]);assert fetch(r[-1])[0].get('code')==200
 assert not re.search(r'[:;]',''.join(r[3:8])),r
savetab('hk.picks.tsv',list(p.values()))
