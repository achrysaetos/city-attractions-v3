"""Local launch page for the extracted archive. All point links target hashed atlas routes."""
from pathlib import Path
from html import escape
from base64 import b64encode
import json,re,math,runpy
R=Path(__file__).resolve().parents[1]
layers=runpy.run_path(str(R/'documentation/Method/Map-layers.py'))
data=layers['read_map'](R/'builds/City-Atlas.html')
box={'sh':(31.234,121.484,10),'ty':(35.683,139.747,16),'ky':(35.004,135.772,10),'os':(34.685,135.501,12),'sz':(22.543,114.049,22),'bj':(39.928,116.395,17),'tw':(25.047,121.537,12),'hk':(22.294,114.165,10),'sg':(1.291,103.854,10)}
palette={'land':'#efede2','park':'#c0d9b7','water':'#9bc6cc','river':'#9bc6cc','major':'#fffdf6','main':'#fffefb','mid':'#fffefa','small':'#fffefa'}
def fragment(c,z):
 lat,lon,span=box[c]
 width,height=400,141
 b=400*111.195/span;a=b*math.cos(lat*math.pi/180)
 def screen(x,y):return round((x-lon)*a+width*.5),round((lat-y)*b+height*.5)
 bag={k:[]for k in palette}
 for key,ax in layers['paths'](z['geo'],data['layers']):
  if key not in bag:continue
  for line in ax:
   pts=[]
   for x,y in line:
    xy=screen(x,y)
    if not pts or xy!=pts[-1]:pts.append(xy)
   if len(pts)<2:continue
   x,y=zip(*pts)
   if max(x)<-1 or max(y)<-1 or min(x)>width+1 or min(y)>height+1:continue
   fill=key in ('land','park','water')
   if fill and ((max(x)-min(x))*(max(y)-min(y))<5 or len(pts)<3):continue
   bag[key].append('M'+' '.join(f'{i},{j}'for i,j in pts)+('Z'if fill else ''))
 background=palette['water']if bag['land']else palette['land']
 shapes=[f'<svg class="basemap" viewBox="0 0 {width} {height}" preserveAspectRatio="xMidYMid slice" aria-hidden="true" style="background:{background}">']
 for k,ls in bag.items():
  if not ls:continue
  if k in ['land','water','park']:
   shapes.append('<path fill="'+palette[k]+'" d="' +''.join(ls)+'"/>')
  else:
   wt={'river':'1.15','major':'1.9','main':'1.25','mid':'.85','small':'.65'}[k]
   shapes.append(f'<path fill="none" stroke="{palette[k]}" stroke-width="{wt}" d="'+''.join(ls)+'"/>')
 for p in reversed(z['rows']):
  x,y=screen(p['lon'],p['lat'])
  if 3<x<397 and 3<y<138:
   attr='3.8" fill="#ae4126'if p['grade']=='22'else '2.75" fill="#1e5952'
   shapes.append(f'<circle cx="{x}" cy="{y}" r="{attr}" stroke="#fff" stroke-width="1"/>')
 return ''.join(shapes)+'</svg>'
cards=[];db=[]
for c,z in data['cities'].items():
 meta=z['meta'];name=meta['city'];nat=meta['local']if c!='sg'else'新加坡'
 s=sum(x['grade']=='22'for x in z['rows'])
 a=next(x for x in z['rows']if x['group']=='A')
 cards.append(f'''<article><a class="tile" href="City-Atlas.html#{c}" aria-label="Open {name} map">{fragment(c,z)}
 <div class="pair"><h2>{name}</h2><span class="native">{nat}</span><b>↗</b></div>
 <p>{len(z['rows'])} places &nbsp;·&nbsp; {s} signature &nbsp;·&nbsp; {len(meta['routes'])} outings</p></a>
 <div class="first">Explore <a href="City-Atlas.html#{c}/{a['key']}">{escape(a['name'])}</a></div></article>''')
 for p in z['rows']:
  db.append([p['uid'],p['name'],p['native'],name,p['category'],p['area'],p['rank'],' '.join(list(dict.fromkeys([p['tag'],*p['aliases'],*(z['words'].get(p['key']) or [])])))])
page=(R/'ui/start.html').read_text()
for k in ('newsreader','dmsans'):
 page=page.replace('__'+k+'__',b64encode((R.parent/'atlas2/fonts'/f'{k}.ttf').read_bytes()).decode())
page=page.replace('__tiles__','\n'.join(cards)).replace('__db__',json.dumps(db,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c').replace('>',r'\u003e'))
page=page.replace('__places__',format(len(db),',')).replace('__trips__',str(sum(len(z['meta']['routes'])for z in data['cities'].values())))
(R/'documentation/START.html').write_text(page)
print('Start page',len(page),len(cards),'cities',len(db),'launch links')
