"""Offline user flows that require real visit data, run with the website disconnected."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,os,re,json
out=Path('qa/travel')
out.mkdir(parents=True,exist_ok=True)
def check(b,file,w,h):
 p=b.new_page(viewport={'width':w,'height':h},offline=True,device_scale_factor=1)
 p.set_default_timeout(5000)
 errs=[];web=[]
 p.on('pageerror',lambda e:errs.append(str(e)))
 p.on('request',lambda r:web.append(r.url) if r.url.startswith('http')else None)
 p.set_content(file.read_text(),timeout=37000);p.wait_for_timeout(340)
 js=p.evaluate
 def shot(lbl):
  p.wait_for_timeout(320);p.screenshot(path=str(out/f'{w}-{lbl}.png'))
 def city(c):js('c=>newCity(c)',c)
 def point(c,k):
  js('([c,k])=>newCity(c,k)',[c,k]);p.wait_for_timeout(290)
  return p.locator('#details').inner_text()
 for c in js('codes'):
  city(c);p.wait_for_timeout(70)
  assert js('all.length===meta.size && all.length===visible.length && Object.keys(meta.distribution).length===5'),c
  assert js('all.every(p=>p.station==null||stations.some(st=>st.name==p.station[0]))'),c
  assert js('document.documentElement.scrollWidth<=innerWidth+2'),(c,w)
  for q in js('all.filter(x=>x.also?.length).flatMap(x=>x.also.map(u=>[x.key,u[1]]))')[:3]:
   js('q=>{state.query=q;repaint()}',q[1])
   assert js('id=>visible.some(x=>x.key==id)',q[0]),(c,q)
  js('reset()')
 for c,k,phrase,slug in [('os','w19838','From 6 Jan 2027','dates'),('ky','w440334','Borderline','marginal'),('tw','w1786710','Access check','reopened'),('sz','p33373811','Kempinski','tech'),('bj','c76631','Ditan Ginkgo','feature')]:
  t=point(c,k)
  assert phrase in t,(phrase,t[:158])
  assert js("document.querySelector('#details').scrollWidth <= document.querySelector('#details').clientWidth+1"),c
  shot(slug)
  links=js("[...document.querySelectorAll('#details a')].map(e=>[e.href,e.getAttribute('target'),e.innerText])")
  assert all(u.startswith(('https://','http://')) and target=='_blank' for u,target,_ in links)
 city('ky')
 p.locator('#filterButton').click();p.locator('#fGuard').select_option('variant');p.locator('#settings button[type=submit]').click()
 assert js('visible.some(x=>x.key=="w440334") && visible.every(x=>x.alternative)'),w
 city('os')
 p.locator('#filterButton').click();p.locator('#fGuard').select_option('date');p.locator('#settings button[type=submit]').click()
 assert js('visible.some(x=>x.key=="w19838") && visible.every(x=>x.access)'),w
 shot('dateoptions')
 print(w,'checked',errs,web)
 assert not errs and not web
 p.close()
if __name__=='__main__':
 with sync_playwright()as node:
  b=node.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
  for w,h in [(1440,926),(390,844),(340,715)]:
   check(b,Path(sys.argv[1]),w,h)
  b.close()
