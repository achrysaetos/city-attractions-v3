"""Create source-pair rows from the public product detail pages, without uniting unlike offers or venue reviews."""
import json,re,csv,collections,hashlib
from pathlib import Path
from math import sqrt
from coordinates import distance,gcjwgs
root=Path('.')
data={d['url']:d for f in Path('public').glob('*.json') if (d:=json.loads(f.read_text()))}
raw={a[0]:a for a in json.loads(Path('../common/geo/sz-poi.json').read_text())}
station={a[0]:a for a in json.loads(Path('../checks/sz.entry.json').read_text())}
new=[]
def item(key,street,pin,entry,aliases,link,detail,access,reason,limitation,docs,area,code='E'):
 anchor=raw[pin]
 pt=anchor[1:3]
 proof='https://www.openstreetmap.org/'+('way/'if pin.startswith('w') else 'node/')+pin[1:]
 gate=station[entry] if entry else None
 obs=[]
 for url in docs:
  doc=data[url]
  assert len(doc['structured'])==1
  s=doc['structured'][0];rt=s['rating']
  assert s['@type']=='Product' and (rt['worstRating'],rt['bestRating'])==(1,5)
  assert s['sku'] in url and 0<rt['reviewCount'] and 1<=rt['ratingValue']<=5
  source='Klook' if 'klook.com'in url else 'KKday'
  if source=='Klook':
   if not any(str(rt['reviewCount']) in tx and (('則評價' in tx)or('reviews' in tx)) for tx in doc['facts']):raise ValueError('Missing displayed review total')
   coord=tuple(float(s['geo'][k])for k in ('latitude','longitude'))
  else:
   coord=next(tuple(float(x[k]) for k in ('latitude','longitude')) for x in doc.get('product_facts',[])if 'latitude' in x)
  obs.append({'source':source,'source_id':s['sku'],'r':rt['ratingValue'],'v':rt['reviewCount'],'scale':'1–5','date':doc['date'],'url':url,'source_name':s['name'],'source_scope':'Diagnostic admission pass for this branch. No isolated instruction or activity report.','source_lat_raw':coord[0],'source_lon_raw':coord[1],'gcj_hypothesis_distance_m':round(distance(gcjwgs(*coord),pt)),'snapshot':'public/'+hashlib.sha256(url.encode()).hexdigest()[:16]+'.json'})
 assert len({s['source'] for s in obs})==len(obs)
 for o in obs:
  new.append({'visit':key,'group':code,'name':aliases.split(' | ')[0],'native':aliases.split(' | ')[1],'aliases':aliases,'candidate_link':link,'area':area,'addr':street,'lat':pt[0],'lon':pt[1],'pin_label':anchor[3],'pin_kind':('named podium complex' if pin=='w778406394' else 'mall footprint' if pin.startswith('w') else 'named public bath'),'pin_id':pin,'pin_url':proof,'rail_entry':(gate[0]+' '+(gate[3] or gate[-1])+' '+str(round(distance(pt,gate[1:3])))+' m straight-line') if gate else '',**o,'q_for_same_activity':'','route':'','payoff':detail,'access':access,'comparison':reason,'caveat':limitation})
item('kl123540','田厦国际中心AB楼2–3层，桃园路，南山区 (田厦金牛广场)','n12756457230','n2429042018',
 'Aqila Tangquan | 阿奇拉·汤泉生活 | 阿奇拉湯泉生活 | Aqila Tangquan Life','New activity. No matched candidate in sz.json.',
 'Use a bath pass to alternate between the pools, seasonal fruit bar, library and arcade. The separate beginner dive option adds about 25 minutes with an instructor in the indoor dive pool.',
 'From Taoyuan station exit A walk to Tianxia Jinniu Plaza. Bring valid ID for registration. Verify package inclusions. The introductory dive has age and health restrictions.',
 'The most distinctive bath complex investigated, with a dedicated dive pool beside a two-storey social bathhouse. The OSM bath node sits 37 m from the named commercial site.',
 'The scores cover the single-site leisure offering, including different packages. Do not describe them as dive-lesson reviews or promise included diving, massage or a natural spring. KKday calls the site 田厦国际中心 and Klook calls it 田厦金牛广场.',
 ['https://www.klook.com/zh-HK/activity/123540-aqila-tangquan-life/','https://www.kkday.com/zh-hk/product/251891'],'Nanshan')
item('kl161623','中洲滨海商业中心一期 L208B、L309–310，滨河大道9283号，福田区 (中洲湾 C Future City)','w1429423850','n4823463469',
 'KP-FUN at C Future City | KP-FUN潮玩游乐街区 | KP-FUN潮玩遊樂街區 | Zhongzhou Wan | 中洲湾首店','Same physical site as c151735171. Compare for duplication only. Preserve activity and venue review scopes.',
 'Try the mixed-reality kart course on level 2 and compare it with augmented-reality competition and a VR mech game at the original Futian site.',
 'Use the C Future City branch in Futian. KKday timed tickets require an entry deposit that can be lost for overstaying. Under-18s need a parent or guardian. Check game restrictions and the exact pass purchased.',
 'A more technology-oriented visit than the conventional slot cars and bowling at DX-PARK. The independent mall footprint sits 63 m from the starting pool location.',
 'Separate from KP-FUN Super Party at K11 in Shekou. Neither the less-reviewed venue itself nor the mall inherits these activity scores.',
 ['https://www.klook.com/zh-HK/activity/161623-kp-fun-shen-zhen/','https://www.kkday.com/zh-hk/product/286367'],'Futian')
item('kl103756','前海HOP天地 B1-22，兴华一路19号，宝安区','w264955029','n5189066625',
 'DX-PARK 2.0 at Qianhai HOP | 地心公园 | DX-PARK・地心公園 | HOP-DX潮玩运动街区 | DX-PARK 2.0 Geocentric Park','New activity inside the shopping centre c116294802. Never attach these ratings to that mall.',
 'Race slot cars, take the wheel of a bumper car and switch to bowling or the VR zone within the same basement play area.',
 'Walk from Baohua exit B2 into Qianhai HOP. Find unit B1-22 and present the QR voucher. Klook describes wristband re-entry and a QR locker usable without a mainland phone number.',
 'A practical indoor option near OH Bay. KP-FUN offers more distinctive mixed-reality racing on a similar leisure model.',
 'Anchor on the named mall footprint. The KKday map marker does not reconcile with its own address. Klook and KKday agree on the venue, travel directions and single-site activity. Klook detail count 330 supersedes directory card 329.',
 ['https://www.klook.com/activity/103756-hop-dx-sports-shen-zhen/','https://www.kkday.com/zh-hk/product/181292-shenzhen-hop-dx-trendy-sports-street'],'Bao’an')
item('kl134172','港城华庭裙楼1–5层，国花路，福田区 (福田口岸店)','w778406394','n6603938756',
 'Tenz at Futian Port | 汤崎·汤泉生活 | 湯崎·湯泉生活 TENZ | Tangqi Tangquan Life | Tenz Spa Center','Potential former name Water Cube. Do not merge the unlocated t5970301 operator-era page or the separate current Xinzhou Water Cube.',
 'Change into a robe after bathing, test the salt-brick and cave rooms, then break for seasonal fruit or a film. The five-level venue makes the Shenzhen social-bath format easy to try near the border.',
 'Bring valid ID and the Klook voucher. The reception wristband operates the locker and records extra purchases for settlement on departure. Confirm your pass length and any paid extras.',
 'Convenient for the Futian crossing, with less unusual activities than Aqila. The dedicated visitor guide identifies its access from Futian Port.',
 'Use the named complex as anchor. The earlier Klook product 86971 permanently redirects to 134172. The old name mentioned by Klook, Water Cube, has other branches. No rating transfer. No natural spring claim.',
 ['https://www.klook.com/zh-HK/activity/134172-tenz-spa-center-futian-port-store/'],'Futian')
url='https://www.getyourguide.com/shenzhen-l188/shenzhen-future-tech-half-day-tour-with-robotaxi-robotics-t1195947/'
doc=data[url]
ev=doc['events'][0]
assert ev['sku']=='1195947' and any('Begin your journey at the Kempinski Hotel' in x for x in doc['meeting_terms'])
assert '4.8/5' in doc['target_fields'] and '180 reviews' in doc['target_fields'] and ev['aggregateRating']['reviewCount']==180 and ev['aggregateRating']['bestRating']==5
pin=raw['w249529385']; gate=station['n2431806914']
new.append({'visit':'gy1195947','group':'E','name':'CHINA Vistas Future Tech Half-Day Tour','native':'','aliases':ev['name'],'candidate_link':'Alternative to p33373811. Same hotel, different operator, different end. Do not merge or double count.','area':'Nanshan','addr':'Kempinski Hotel Shenzhen, Houhai, Nanshan (深圳凯宾斯基酒店)','lat':pin[1],'lon':pin[2],'pin_label':pin[3],'pin_kind':'named start building, meeting option only','pin_id':pin[0],'pin_url':'https://www.openstreetmap.org/way/249529385','rail_entry':gate[0]+' '+gate[-1]+' '+str(round(distance(pin[1:3],gate[1:3])))+' m straight-line','source':'GetYourGuide','source_id':'1195947','r':4.8,'v':180,'scale':'out of 5','date':doc['date'],'url':url,'source_name':ev['name'],'source_scope':'Tour product, including pickup options','source_lat_raw':'','source_lon_raw':'','gcj_hypothesis_distance_m':'','snapshot':'public/'+hashlib.sha256(url.encode()).hexdigest()[:16]+'.json','q_for_same_activity':'4.800000000','route':'Standard','payoff':'Compare the Apollo Go robotaxi ride with robotic coffee preparation and drink delivery by drone. The described itinerary finishes in Shenzhen Talent Park.','access':'Choose and confirm the Kempinski meeting option. Pickup and drop-off vary by booking. Do not promise the same stop sequence to every passenger.','comparison':'Meaningful alternative to the distinct Gen-Z product at the same starting hotel. One technology tour is enough for the same travel occasion.','caveat':'Use the displayed 4.8/5. Full precision in JSON-LD is '+str(ev['aggregateRating']['ratingValue'])+'. Several package lengths share this score. Do not assign it to the hotel, every itinerary option, or other operators.'})
for row in new:
 row['context_url']=''
 row['additional_url']=''
 if row['visit'] in ['kl134172','kl123540']:
  row['context_url']='https://www.klook.com/zh-HK/blog/深圳按摩-按摩推介-小費/'
 if row['visit']=='kl134172':
  row['additional_url']='https://www.klook.com/activity/134172-tenz-spa-center-futian-port-store/'
 elif row['visit']=='kl103756':
  row['additional_url']='https://www.klook.com/zh-HK/activity/103756-hop-dx-sports-shen-zhen/'
 row['use']='program' if row['source']=='GetYourGuide' else 'diagnostic'
 row['operator']={'kl123540':'Aqila','kl161623':'KP-FUN','kl103756':'DX-PARK','kl134172':'Tenz','gy1195947':'CHINA Vistas'}[row['visit']]
 row['schema_r']=data[row['url']]['structured'][0]['rating']['ratingValue']
 row['display_r']=row['r'] if row['source']!='KKday' else ''
 row['display_v']=row['v'] if row['source']!='KKday' else ''
 row['pair_check']={'Klook':'Detail page display and schema agree.','KKday':'Exact paired 1–5 review figures in product schema.','GetYourGuide':'Exact count on page and in schema. Visible stars in r. Full precision in schema_r.'}[row['source']]
 lag={'123540':'Directory card 262. Dedicated page 263.','251891':'Directory card 4.2 from 91. Dedicated product schema 4.23 from 91.','103756':'Directory card 329. Dedicated page 330.','134172':'Directory card 770. Dedicated page 771.'}
 if str(row['source_id'])in lag:row['pair_check']+=' '+lag[str(row['source_id'])]
 row['regret_hint']='21' if row['use']=='program' else ''
with open('new.tsv','w') as f:
 w=csv.DictWriter(f,fieldnames=list(new[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(new)
for row in new:print(row['visit'],row['pin_id'],row['source'],row['r'],row['v'],row['source_id'],row['q_for_same_activity'],row['gcj_hypothesis_distance_m'],row['snapshot'])
