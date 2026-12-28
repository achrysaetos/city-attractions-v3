from pathlib import Path
from playwright.sync_api import sync_playwright
import csv,io,json
x=json.load(open('builds/proofs/guide-data.json'))
def n(s):return sum(1 for i in x['places'] if s(i))
with sync_playwright()as px:
 b=px.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 p=b.new_page(offline=True,viewport={'width':1280,'height':938},accept_downloads=True)
 errors=[];net=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('request',lambda r:net.append(r.url) if r.url.startswith('http') else None)
 p.set_default_timeout(4500)
 p.set_content(Path('builds/Guide-Comparison.html').read_text())
 js=p.evaluate
 def check(n=0):
  assert not errors,errors
  assert js('shown.length')==n,(n,js('shown.length'))
  assert min(20,n)==p.locator('article').count(),errors
  assert js('document.body.scrollWidth<=window.innerWidth'),js('document.body.scrollWidth')
  assert js('[...document.querySelectorAll(".entry>span, #cols>span")].filter(x=>x.scrollWidth>x.clientWidth+0.5).map(x=>x.innerText)')==[],js('[...document.querySelectorAll(".entry>span, #cols>span")].filter(x=>x.scrollWidth>x.clientWidth+0.5).map(x=>x.innerText)')
 def csv_length(num):
  with p.expect_download()as dl:p.locator('#csv').click()
  r=list(csv.reader(io.StringIO(dl.value.path().read_text(encoding='utf-8-sig'))))
  assert len(r)==num+1 and len(set(map(len,r)))==1
 allp=n(lambda x:x['z']);check(allp)
 js('document.fonts.ready')
 assert js('P.map((x,i)=>card(x,i).length+details(x).length).every(n=>n>20)')==True
 p.screenshot(path='builds/proofs/study.png')
 csv_length(allp)
 for w in [1440,390,328,692]:
  p.set_viewport_size({'width':w,'height':880});p.locator('#reset').click();check(allp)
  if w==390:js('window.scrollTo(0,0)');p.screenshot(path='builds/proofs/study-phone.png')
  p.locator('[data-mode="old"]').click();check(n(lambda x:x['b']))
  p.locator('[data-topic="A"]').click();check(n(lambda x:x['b']and x['g']=='A'))
  p.locator('[data-city="sh"]').click();check(25)
  p.select_option('#kind','no');check(n(lambda x:x['z']and not x['h']and x['g']=='A'and x['c']=='sh'))
  p.select_option('#group','*');p.select_option('#kind','extra');check(n(lambda x:x['b']and x['c']=='sh'and x['orig'] and not x['hh']))
  p.locator('article summary').first.click()
  p.locator('.story .sources').first.wait_for()
  p.fill('#q','XXXyyyyyhzzzz');check(0)
  p.locator('#reset').click()
  p.locator('[data-mode="delta"]').click();check(n(lambda x:x['z']!=x['b']))
  p.locator('[data-city="sg"]').click();check(n(lambda x:x['c']=='sg'and x['b']!=x['z']))
  p.locator('article summary').first.click();p.locator('.sources').first.wait_for()
  if w==390:p.screenshot(path='builds/proofs/study-cards.png')
  p.select_option('#kind','leads');p.fill('#q','PotteryPlease');check(1)
  p.locator('#reset').click();check(allp)
  p.locator('button[data-step="1"]').click()
  assert js('page')==1
  p.locator('button[data-step="-1"]').click()
  assert js('page')==0
  for code,y in x['cities'].items():
   p.select_option('#city',code);check(y['stats'][3])
   p.select_option('#kind','yes');check(y['stats'][4])
   p.select_option('#kind','no');check(y['stats'][3]-y['stats'][4])
   p.select_option('#kind','now')
  print(w,'ok',flush=True)
 assert not net and not errors,(net,errors)
 b.close()
