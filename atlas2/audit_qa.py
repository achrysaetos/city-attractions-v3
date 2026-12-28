from pathlib import Path
from playwright.sync_api import sync_playwright
import json,io,csv
doc=Path('../outputs/city-atlas-261226/Ranking-audit.html').read_text()
with sync_playwright()as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'],headless=True)
 errors=[]
 for w,h in [(1366,835),(390,844),(320,640),(740,950),(1024,768)]:
  tab=b.new_page(offline=True,accept_downloads=True,viewport={'width':w,'height':h})
  tab.on('pageerror',lambda e:errors.append(str(e)))
  tab.set_content(doc)
  tab.set_default_timeout(4500)
  tab.evaluate("document.fonts.ready")
  q=tab.locator
  def verify(n):
   assert q('article').count()==n
   assert tab.evaluate("document.body.scrollWidth<=innerWidth"),w
   assert tab.evaluate("Array.from(document.querySelectorAll('article')).every(a=>a.offsetWidth+1>=a.scrollWidth)"),w
  def shot(k):
   if w in [320,390,1366]:tab.screenshot(path='checks/retest'+str(w)+'-'+k+'.png')
  def download(n):
   with tab.expect_download()as pp:q('#export').click()
   data=list(csv.DictReader(io.StringIO(pp.value.path().read_text(encoding='utf-8-sig'))))
   assert len(set(r['Record ID'] for r in data))==n
   assert all(r['Source link'].startswith('https://')for r in data)
   assert len(data)==q('article a').count()
   assert all(None not in r for r in data)
  verify(183);shot('out');download(183)
  q('#dest').select_option('Taiwan');verify(127)
  q('#order').select_option('stars');q('#reset').click()
  q('[data-set=conflicts]').click();verify(405);download(405)
  q('#large').check();verify(36);download(36);shot('check')
  q('#dest').select_option('Shanghai');verify(3);q('#find').fill('qibao');verify(1);shot('qibao');q('#find').fill('znonexistent');verify(0)
  q('[data-set=examples]').click();verify(25);shot('ex');download(25)
  q('#find').fill('tsukiji');verify(1)
  q('summary').first.click();assert q('#method').get_attribute('open')is not None
  print('ok',w,h,flush=True)
  tab.close()
 b.close()
 assert not errors,errors
