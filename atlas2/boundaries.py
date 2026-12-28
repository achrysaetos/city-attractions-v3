from acquire import *
import sys
sys.path.insert(0,'packages')
from shapely.geometry import shape, mapping
from shapely.ops import unary_union
from collections import defaultdict
JWARD={'ky':{26101:'Kita',26102:'Kamigyo',26103:'Sakyo',26104:'Nakagyo',26105:'Higashiyama',26106:'Shimogyo',26107:'Minami',26108:'Ukyo',26109:'Fushimi',26110:'Yamashina',26111:'Nishikyo'},
 'os':{27102:'Miyakojima',27103:'Fukushima',27104:'Konohana',27106:'Nishi',27107:'Minato',27108:'Taisho',27109:'Tennoji',27111:'Naniwa',27113:'Nishiyodogawa',27114:'Higashiyodogawa',27115:'Higashinari',27116:'Ikuno',27117:'Asahi',27118:'Joto',27119:'Abeno',27120:'Sumiyoshi',27121:'Higashisumiyoshi',27122:'Nishinari',27123:'Yodogawa',27124:'Tsurumi',27125:'Suminoe',27126:'Hirano',27127:'Kita',27128:'Chuo'}}
TWREG={'台東縣':'Taitung County','宜蘭縣':'Yilan County','台北市':'Taipei','雲林縣':'Yunlin County','桃園縣':'Taoyuan','屏東縣':'Pingtung County','台中市':'Taichung','台南市':'Tainan','基隆市':'Keelung','連江縣':'Matsu Islands','南投縣':'Nantou County','澎湖縣':'Penghu County','苗栗縣':'Miaoli County','嘉義市':'Chiayi City','新竹縣':'Hsinchu County','新北市':'New Taipei','花蓮縣':'Hualien County','高雄市':'Kaohsiung','彰化縣':'Changhua County','嘉義縣':'Chiayi County','金門縣':'Kinmen County','新竹市':'Hsinchu City'}
def getdata(url,f):
 file=Path('geo/'+f+'.json')
 if file.exists():return load(file)
 q=httpx.get(url,follow_redirects=True,timeout=60)
 if q.status_code!=200:print(f,'failed',q.status_code);return
 obj=q.json()
 dump(file,obj)
 return obj
def savegeo(c,d,dt=.00005):
 out={}
 for k,ls in d.items():
  q=unary_union([x.buffer(0) if not x.is_valid else x for x in ls])
  if not q.is_valid:q=q.buffer(0)
  q=q.simplify(dt)
  out[k]=mapping(q)
 dump('geo/'+c+'-areas.json',out)
 print(c,len(out),' '.join(out)[:150],flush=True)
def sg():
 if not Path('geo/sgfull.json').exists():
  info=load('debug/sgur2')
  g=getdata(info['data']['url'],'sgfull')
 else:g=load('geo/sgfull.json')
 if g and 'features' in g:
  print('sg',len(g['features']),str(g['features'][0]['properties'])[:250])
  d=defaultdict(list)
  for f in g['features']:
   p=f['properties']
   # URA planning area or subzone with parent name
   name=p.get('PLN_AREA_N') or p.get('PLN_AREA') or p.get('PLN_AREA_NAME')
   if not name:
    tabs=html.fromstring(p.get('Description') or '<div></div>')
    kval={t[0].text_content().strip():t[1].text_content().strip() for t in tabs.xpath('//tr') if len(t)==2}
    name=kval.get('PLN_AREA_N')
   if not name: print('unknown',str(kval)[:340]);break
   d[name.title()].append(shape(f['geometry']))
  if len(d)>1:savegeo('sg',d)
def jap():
 for c in ('os','ky'):
  d=defaultdict(list)
  for code,en in JWARD[c].items():
   s=str(code)
   if code in (26101,27102):q=load('debug/jp'+c)
   else:
    url=f'https://raw.githubusercontent.com/niiyz/JapanCityGeoJson/master/geojson/{s[:2]}/{s}.json'
    q=getdata(url,s)
    time.sleep(.55)
   if not q:continue
   for f in q['features']:
    # Some disjoint marine polygons were exported as interior rings.
    from shapely import make_valid
    v=shape(f['geometry'])
    if not v.is_valid: v=make_valid(v).buffer(0)
    d[en].append(v)
  savegeo(c,d)
def two():
 for c,k in [('tw','twgeo'),('ty','tkygeo')]:
  d=defaultdict(list)
  for f in load('debug/'+k)['features']:
   p=f['properties']
   if c=='tw':name=TWREG[p['name']]
   elif p['ward_ja']=='利島村':name='Toshima Island'
   else:name=re.sub(r' (Shi|Ku|Cho|Mura|Machi|Son)$','',p['ward_en'] or 'Tokyo Bay')
   d[name].append(shape(f['geometry']))
  savegeo(c,d)
if __name__=='__main__':
 for x in sys.argv[1:]:globals()[x]()
