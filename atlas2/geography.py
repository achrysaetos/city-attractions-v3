import sys
sys.path.insert(0,'packages')
import shapely
from math import sin,cos,pi,radians,sqrt,hypot,atan2
from functools import lru_cache
from pypinyin import lazy_pinyin
from shapely.geometry import shape, Point
from shapely.ops import transform
from acquire import load
from pathlib import Path
CITIES={'sh':'Shanghai','ty':'Tokyo','ky':'Kyoto','os':'Osaka','sz':'Shenzhen','bj':'Beijing','tw':'Taipei','hk':'Hong Kong','sg':'Singapore'}
CN={'sh':'上海','bj':'北京','sz':'深圳'}
NATIVE={'ty':'東京都','ky':'京都市','os':'大阪市','tw':'臺北市','hk':'香港','sg':'Singapore',**CN}
MAJOR={'sh':(31.231,121.474),'ty':(35.681,139.767),'ky':(35.01,135.768),'os':(34.67,135.501),'bj':(39.91,116.391),'sz':(22.543,114.055),'sg':(1.3,103.85),'hk':(22.3,114.17),'tw':(25.045,121.528)}
def bdgcj(lat,lon):
 x=lon-0.0065;y=lat-0.006
 z=sqrt(x*x+y*y)-.00002*sin(y*pi*3000/180)
 theta=atan2(y,x)-.000003*cos(x*pi*3000/180)
 return (z*sin(theta),z*cos(theta))
def gcjdelta(lat,lon):
 a=6378245.;e=0.006693421622965943
 x=lon-105;y=lat-35
 h=(20*sin(6*x*pi)+20*sin(2*x*pi))*2/3
 dy=-100+2*x+3*y+0.2*y*y+0.1*x*y+0.2*sqrt(abs(x))+h+(20*sin(y*pi)+40*sin(y*pi/3)+160*sin(y*pi/12)+320*sin(y*pi/30))*2/3
 dx=300+x+2*y+0.1*x*x+0.1*x*y+0.1*sqrt(abs(x))+h+(20*sin(x*pi)+40*sin(x*pi/3)+150*sin(x*pi/12)+300*sin(x*pi/30))*2/3
 f=radians(lat);a1=1-e*sin(f)**2;a2=sqrt(a1)
 return (dy*180/(a*(1-e)/(a1*a2)*pi),dx*180/(a/a2*cos(f)*pi))
def wgsgcj(lat,lon):
 dy,dx=gcjdelta(lat,lon)
 return lat+dy,lon+dx
def gcjwgs(lat,lon):
 a,b=lat,lon
 for _ in range(4):
  dy,dx=gcjdelta(a,b)
  a=lat-dy;b=lon-dx
 return a,b
def gcj2wgs(x,y):
 a,b=gcjwgs(y,x)
 return b,a
def distance(a,b):
 la,lo=a;lb,lp=b
 return hypot((lo-lp)*cos(radians((la+lb)/2)),la-lb)*111195
CNAREA={'浦东新区':'Pudong','朝阳区':'Chaoyang','西城区':'Xicheng','东城区':'Dongcheng','石景山区':'Shijingshan','延庆区':'Yanqing','长宁区':'Changning','静安区':"Jing’an",'宝安区':"Bao’an",'西安区':"Xi’an",'大鹏新区':'Dapeng','光明新区':'Guangming','雄安新区':"Xiong’an",'坪山新区':'Pingshan','龙华新区':'Longhua','浦东区':'Pudong','闵行区':'Minhang','昌平区':'Changping','密云区':'Miyun'}
def cname(s):
 return CNAREA.get(s,''.join(lazy_pinyin(s.removesuffix('区'))).capitalize())
@lru_cache(None)
def china_bounds(city):
 ret={}
 for f in load('geo/'+city+'.json')['features']:
  if not f.get('geometry'):continue
  r=f['properties']; name=cname(r['name'])
  geom=shape(f['geometry'])
  if not geom.is_valid:geom=geom.buffer(0)
  geom=transform(gcj2wgs,geom)
  ret[name]=geom
 return ret
def nearest_area(bounds,lat,lon):
 q=Point(lon,lat)
 for k,a in bounds.items():
  if a.intersects(q):return k,0
 nearest=min((v.distance(q),k) for k,v in bounds.items())
 return nearest[1],int(nearest[0]*111195)
def check_china(city,lat,lon):
 return nearest_area(china_bounds(city),lat,lon)
if __name__=='__main__':
 for c in ('sh',):
  print(c,check_china(c,*MAJOR[c]))
  print([check_china(c,*x) for x in [(31.239689,121.499755),(31.240261,121.490577)]])
HKAREA=dict(zip('中西区 湾仔区 东区 南区 油尖旺区 深水埗区 九龙城区 黄大仙区 观塘区 荃湾区 屯门区 元朗区 北区 大埔区 西贡区 沙田区 葵青区 离岛区'.split(),'Central & Western|Wan Chai|Eastern|Southern|Yau Tsim Mong|Sham Shui Po|Kowloon City|Wong Tai Sin|Kwun Tong|Tsuen Wan|Tuen Mun|Yuen Long|North|Tai Po|Sai Kung|Sha Tin|Kwai Tsing|Islands'.split('|')))
@lru_cache(None)
def bounds(city):
 if city in CN:return china_bounds(city)
 if city=='tw':return {name:shape(geom)for name,geom in load('geo/taipei-areas.json').items()}
 if city=='hk' and not Path('geo/hk-areas.json').exists():
  d={HKAREA[f['properties']['name']]:shape(f['geometry']).buffer(0) for f in load('geo/hk.json')['features']}
  return d
 return {name:shape(g) for name,g in load('geo/'+city+'-areas.json').items()}
@lru_cache(None)
def which_area(city,lat,lon):
 return nearest_area(bounds(city),lat,lon)
