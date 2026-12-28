from visits import *
import base64,runpy,html,math,re
from html import escape as h
from urllib.parse import quote
from xml.etree import ElementTree as ET
out=base.parents[1]/'outputs/five-category-atlas'
lib=runpy.run_path(str(release/'Method/Map-layers.py'))
atlas=lib['read_map'](release/'City-Atlas.html')
z=atlas['cities']['sh']
style={'land':'#f1eee5','park':'#c0d7bc','water':'#a5cfd4','river':'#a5cfd4','major':'#ffffff','main':'#ffffff','mid':'#ffffff','small':'#faf9f5'}
def xy(lon,lat):
 return (round((lon-121.403)*5500),round((31.278-lat)*6440))
def link(title,url):
 return '<a href="'+h(url,quote=True)+'" target="_blank" rel="noopener noreferrer">'+h(title)+' ↗</a>'
def map_uri(v):
 s={1:'上海 龙美术馆西岸馆',2:'Speak Low 复兴中路579号 上海',3:'泰安门 镇宁路465弄161号 上海',8:'和平饭店爵士酒吧 南京东路20号 上海',10:'味香斋 雁荡路14号 上海',11:'Fotografiska 上海 光复路127号',13:'石库门屋里厢 上海 太仓路181弄25号'}.get(v['i'],'上海 '+v['native'])
 return 'https://www.google.com/maps/search/?api=1&query='+quote(s)
def map_svg():
 width,height=662,768
 bag={k:[] for k in style}
 for layer,data in lib['paths'](z['geo'],atlas['layers']):
  if layer not in bag:continue
  for line in data:
   points=[]
   for lon,lat in line:
    pt=xy(lon,lat)
    if not points or points[-1]!=pt:points.append(pt)
   if len(points)<2:continue
   xs,ys=zip(*points)
   if min(xs)>width or max(xs)<0 or min(ys)>height or max(ys)<0:continue
   big=layer in ('land','water','park')
   if big and ((max(xs)-min(xs))*(max(ys)-min(ys))<5 or len(points)<3):continue
   bag[layer].append('M'+' '.join(f'{a},{b}'for a,b in points)+('Z'if big else ''))
 bg=style['water'if bag['land']else 'land']
 svg=[f'<svg id="map" style="background:{bg}" aria-label="Central Shanghai. Select any numbered candidate." viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">']
 for l,paths in bag.items():
  if not paths:continue
  attr=f'fill="{style[l]}"'if l in ('land','water','park')else 'fill="none" stroke="%s" stroke-width="%s"'%(style[l],{'river':1.5,'major':3.5,'main':2.4,'mid':1.5,'small':0.9}[l])
  svg.append('<path '+attr+' d="' +''.join(paths)+'"/>')
 for x,y,name in [(118,196,'JING’AN'),(518,81,'HONGKOU'),(463,429,'HUANGPU'),(107,608,'XUHUI'),(576,357,'PUDONG'),(85,318,'CHANGNING')]:
  svg.append(f'<text class="district" x="{x}" y="{y}">{name}</text>')
 for q in z['rows']:
  x,y=xy(q['lon'],q['lat'])
  if 4<x<width-4 and 4<y<height-4:svg.append(f'<circle class="old" cx="{x}" cy="{y}" r="4.8"><title>{h(q["name"])}</title></circle>')
 for x,y,name in [(93,281,'Jing’an Temple'),(417,321,'People’s Square'),(550,237,'The Bund'),(74,469,'Wukang Rd'),(218,635,'Longhua Temple')]:
  svg.append(f'<text x="{x}" y="{y}" class="landmark">{name}</text>')
 svg.append('<g transform="translate(21,706)"><rect x="0" y="0" width="106" height="44" rx="6" fill="#fffef8" fill-opacity=".94"/><text x="15" y="20" font-size="15" fill="#264643" font-weight="600">1 km</text><path d="M16,28 v5 h58 v-5" fill="none" stroke="#264643" stroke-width="2"/></g><g transform="translate(37,44)"><path d="M0,-15 L10,14 L0,9 L-10,14Z" fill="#123f3a" stroke="#fff" stroke-width="1.3"/><text x="0" y="34" font-size="18" fill="#123f3a" font-weight="700" text-anchor="middle">N</text></g>')
 offsets={11:(-17,5),9:(9,-5),10:(-9,-8),13:(18,-4),2:(-9,10)}
 for v in visits:
  i=v['i'];x,y=xy(v['lon'],v['lat'])
  dx,dy=offsets.get(i,(0,0));a,b=x+dx,y+dy
  group='primary'if i<=8 else 'extra'
  svg.append(f'<a href="#stop{i}" class="dot {group}" data-id="{i}" aria-label="Read {i}. {h(v["title"])}"><title>{h(v["title"])}</title><line x1="{x}" x2="{a}" y1="{y}" y2="{b}" stroke="#872e1a" stroke-width="3"/><circle class="pin" cx="{a}" cy="{b}" r="20"/><text class="num" x="{a}" y="{b+7}">{i}</text></a>')
  if i in [1,4]:
   label='West Bund · walk start'if i==1 else 'West Bund Museum'
   svg.append(f'<text x="{a+29}" y="{b+6}" class="callout">{label}</text>')
 svg.append('</svg>')
 return ''.join(svg)
def format_ratings(k):
 q=T[k]
 if not q:return '<p class="small">No matched review listing for the walk. Its pin marks the Long Museum start.</p>'
 render=[]
 for o in q:
  label=o["Source"]+' · '+o['Stars']+' ★  /  '+format(int(o['Count']),',')
  if o["Source ID"]=='sh-c18176885':label='Ctrip nearby shops · 4.8 ★  /  94'
  render.append(link(label,o['Listing URL']))
 return '<div class="sources">' + ''.join(render)+'</div>'
def case(v):
 i=v['i'];key=v['key'];qs=T.get(key,[])
 cls='primary'if i<=8 else 'extra'
 desc='No area listing'if i==1 else f'{qs[0]["Stars"]} ★ · {int(qs[0]["Count"]):,} reviews'
 layer=' <b>Passes with lower minimums</b>'if key in ten else ''
 src=''.join(link(text,url)for text,url in v['sources'])
 cite=''
 if i!=1:
  pubs=sorted(set(z['Publisher family']for z in guidelist[key]))
  cite=f'<p class="small">Original guide evidence · {len(pubs)} publisher '+('family'if len(pubs)==1 else 'families')+'<br>'+h(' · '.join(pubs))+'</p>'
 return f'''<details class="stop {cls}" id="stop{i}" data-no="{i}" {'open'if i==1 else ''}>
 <summary><span class="marker">{i}</span><span class="text"><span class="meta">{h(v['category'])} &nbsp;·&nbsp; {desc}</span><strong>{h(v['title'])}</strong></span><span class="plus"></span></summary>
 <div class="body"><div class="local">{h(v['native'])} <span>·</span> {link('Map search',map_uri(v))}</div><p class="loc">{h(v['loc'])}</p>
 <p>{h(v['reason'])}</p><div class="call"><div class="eyebrow">Why it missed{layer}</div>{h(v['bar'])}</div>
 <div class="eyebrow">Check the case</div><div class="sources">{src}</div>{cite}
 <div class="eyebrow">Original review evidence</div>{format_ratings(key)}
 <div class="reflink"><span>{key if i!=1 else 'sh-A32 · sh-A298'}</span><a href="#overview">Back to map ↑</a></div></div></details>'''
def indexitem(k):
 v=G[k];x=d[k]
 better={'c80258':'Bund Sightseeing Tunnel','w6897910':'A Da Scallion Pancakes','c11142852':'Chunfeng Songyuelou, City God Temple','c18176885':'Xing Guang Camera Market','c10561431':'Jesse Restaurant','c453399':'Lu Bo Lang','t459928':'Huxinting Teahouse','w119782':'Wei Xiang Zhai','t311589':'Former HSBC Building','t3362132':'Westgate Isetan, historical listing'}
 name=better.get(k[3:],v['Place'])
 pubcount=int(v['Publisher groups'])
 idx=next((q['i']for q in visits if q['key']==k),0)
 tip=f'<a href="#stop{idx}" data-go="{idx}">See note {idx} ↑</a>'if idx else ''
 links={o['Publisher family']:o['URL']for o in guidelist[k]}
 assert len(links)==pubcount
 articles=''.join(link(c,u)for c,u in sorted(links.items()))
 note='Passes with 10% lower review-count minimums'if k in ten else ('Rating veto'if x['Veto source IDs']else 'Below threshold')
 return f'''<details class="evidence" data-cat="{h(x['Category'])}" data-ten="{int(k in ten)}"><summary><span><strong>{h(name)}</strong><small>{h(x['Category'])} · {pubcount} publisher families</small></span><span class="rating">{x['Lead stars']} ★ <small>{int(x['Lead count']):,} reviews</small></span><span class="plus"></span></summary><div class="ebody"><p><b>{note}</b> · {h(x['Explanation'])}</p>{format_ratings(k)}<p>One article per publisher family</p><div class="sources">{articles}</div><div class="reflink"><span>{k}</span>{tip}</div></div></details>'''
def kml():
 K='http://www.opengis.net/kml/2.2'
 ET.register_namespace('',K)
 def sub(root,tag,value=None,**attrs):
  item=ET.SubElement(root,'{'+K+'}'+tag,**attrs)
  if value is not None:item.text=value
  return item
 root=ET.Element('{'+K+'}kml')
 doc=sub(root,'Document')
 sub(doc,'name','Shanghai · A second look')
 sub(doc,'description','13 possible omissions from the December 2026 atlas. Each pin is approximate. The West Bund pin marks a walk start. Map data © OpenStreetMap contributors, ODbL 1.0. https://www.openstreetmap.org/copyright')
 for level,color in [('primary','ff2545c0'),('extra','ff564114')]:
  st=sub(doc,'Style',id=level);ico=sub(st,'IconStyle');sub(ico,'color',color)
 for low,high,tag,name in [(1,8,'primary','First choices'),(9,13,'extra','Consider on a nearby visit')]:
  folder=sub(doc,'Folder');sub(folder,'name',name)
  for v in visits[low-1:high]:
   el=sub(folder,'Placemark',id='shx'+str(v['i']))
   sub(el,'name',str(v['i'])+'. '+v['title'])
   sub(el,'description','<br/>'.join(h(a)for a in [v['native'],v['loc'],v['category'],'',v['reason'],'',v['bar']])+'<br/>'+' · '.join(link(a,b) for a,b in v['sources']))
   sub(el,'styleUrl','#'+tag)
   sub(sub(el,'Point'),'coordinates',str(v['lon'])+','+str(v['lat'])+',0')
 ET.ElementTree(root).write(out/'Shanghai-second-look.kml',encoding='utf-8',xml_declaration=True)
if __name__=='__main__':
 page=(base/'shell.html').read_text()
 for key in ['dmsans','newsreader']:
  s=base.parents[1]/'atlas2/fonts'/key
  page=page.replace('_'+key+'_',base64.b64encode(s.with_suffix('.ttf').read_bytes()).decode()).replace('_lic'+key+'_',h(s.with_suffix('.txt').read_text()))
 text=''.join(indexitem(k)for k in sorted(family,key=lambda k:(-int(G[k]['Publisher groups']),G[k]['Place'].lower())))
 page=page.replace('_map_',map_svg()).replace('_first_',''.join(case(q)for q in visits[:8])).replace('_next_',''.join(case(q)for q in visits[8:])).replace('_other_',text)
 (out/'Shanghai-second-look.html').write_text(page)
 kml()
 print('13 case notes',len(page),'characters',len(family),'guide matches and 13 pins')

