from playwright.sync_api import sync_playwright
from pathlib import Path
from xml.etree import ElementTree as ET
import re
from visits import *
out=base.parents[1]/'outputs/five-category-atlas'
s=(out/'Shanghai-second-look.html').read_text()
kml=ET.parse(out/'Shanghai-second-look.kml')
pins=kml.findall('.//{*}Placemark')
assert len(pins)==len(visits)==13
assert len([v for v in visits if v['key'] in family])==9
assert len([v for v in visits if v['key'] in ten])==4
assert len([v for v in family if v in ten])==5
for i,v in enumerate(visits):
 z=pins[i]; lon,lat,_=z.find('.//{*}coordinates').text.split(',')
 assert (float(lon),float(lat))==(v['lon'],v['lat'])
 assert v['title'] in z.find('{*}name').text
assert len(in_scope)==2580 and len(ten)==29
for k in in_scope:
 assert bool(calc(k))==(d[k]['Outcome']!='Below threshold')
assert all((name.startswith('https://')or name.startswith('http://')or name.startswith('#'))for name in re.findall(r'href="(.+?)"',s))
print('Claims and KML pass',flush=True)
with sync_playwright()as node:
 b=node.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 for w in [1450,390,862,325]:
  p=b.new_page(viewport={'height':935,'width':w},offline=True)
  p.set_default_timeout(3100)
  err=[];net=[]
  p.on('pageerror',lambda e:err.append(str(e)))
  p.on('request',lambda r:net.append(r.url) if r.url.startswith('http')else None)
  p.set_content(s)
  p.evaluate('document.fonts.ready')
  assert p.locator('.evidence').count()==41
  assert p.locator('.dot').count()==13
  p.screenshot(path='map-'+str(w)+'.png')
  def validate():
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),w
  validate()
  for i in [2,5,8,9,13,11,1,3,4,6,7,10,12]:
   p.locator('.dot[data-id="%d"]'%i).click()
   assert p.locator('#stop%d[open]'%i).count()==1
   assert p.locator('details.stop[open]').count()==1
   validate()
  p.select_option('#cat','Areas')
  assert p.locator('#tally').inner_text()=='5 of 41'
  p.locator('#pass').check()
  assert p.locator('#tally').inner_text()=='1 of 41'
  p.select_option('#cat','')
  assert p.locator('#tally').inner_text()=='5 of 41'
  p.locator('#pass').uncheck()
  p.locator('details.evidence summary').first.click()
  validate()
  assert p.locator('details.evidence[open] a').count()>=8
  p.locator('#evidence').scroll_into_view_if_needed()
  assert p.evaluate('Array.from(document.querySelectorAll("a[href]")).every(a=>!a.getAttribute("href").startsWith("#")||document.getElementById(a.getAttribute("href").slice(1)))')
  assert not err and not net,(err,net)
  print(w,'width rendered and all map controls and filters pass',flush=True)
  p.close()
 b.close()
