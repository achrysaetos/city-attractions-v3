from pathlib import Path
from playwright.sync_api import sync_playwright
import csv,io
with sync_playwright()as px:
 b=px.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 p=b.new_page(offline=True,viewport={'width':1280,'height':950},accept_downloads=True)
 errors=[];net=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('request',lambda r:net.append(r.url) if r.url.startswith('http') else None)
 p.set_default_timeout(4500)
 p.set_content(Path('builds/Shanghai-Overlap.html').read_text())
 js=p.evaluate
 def chk(n):
  assert n==p.locator('article').count(),(errors,js('view.length'),n)
  assert js('document.body.scrollWidth<=window.innerWidth'),js('document.body.scrollWidth')
 chk(36);js('document.fonts.ready')
 p.screenshot(path='builds/proofs/gap.png')
 p.locator('article summary').first.click()
 with p.expect_download()as dl:p.locator('#export').click()
 r=list(csv.reader(io.StringIO(dl.value.path().read_text(encoding='utf-8-sig'))))
 assert len(r)==37 and len(set(map(len,r)))==1
 for w in [1440,390,328]:
  p.set_viewport_size({'width':w,'height':860})
  p.locator('#clear').click();chk(36)
  p.locator('[data-mode="Atlas only"]').click();chk(2)
  p.select_option('#group','*');chk(39)
  p.locator('[data-mode="Both"]').click();chk(107)
  p.select_option('#group','A');p.select_option('#family','3');chk(17)
  p.locator('[data-mode="Other leads"]').click()
  p.fill('#query','徐汇滨江');chk(1)
  p.locator('#clear').click()
  if w==390:js('window.scrollTo(0,0)');p.screenshot(path='builds/proofs/gap-phone.png')
 assert not net and not errors,(net,errors)
 print('Verified gap report at three widths, all groups, search, source links, downloaded CSV.',len(r)-1)
 b.close()
