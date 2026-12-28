from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,json,os
def verify(f,szs,out='checks',run=False):
 folder=Path(out)
 folder.mkdir(exist_ok=True,parents=True)
 filepath=Path(f).resolve().as_uri()
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
  for w,h in szs:
   print('size',w,h,flush=True)
   page=b.new_page(viewport={'width':w,'height':h},device_scale_factor=1,offline=True)
   page.set_default_timeout(4500)
   page.on('pageerror',lambda e:print('js error',str(e)[:255],flush=True))
   page.on('console',lambda m:print(m.type,m.text[:160]) if m.type in ('warning','error') else None)
   page.set_content(Path(f).read_text());page.wait_for_timeout(550)
   def shot(k):
    page.wait_for_timeout(370)
    page.screenshot(path=str(folder/f'{w}{k}.png'))
   print('ready',page.title(),page.locator('#items li').count(),page.locator('#mapCount').text_content(),flush=True)
   shot('home')
   if not run:continue
   page.locator('#row-c75611 .opener').click()
   shot('selected')
   page.locator('#details [data-do=close]').click()
   page.locator('#walkButton').click()
   shot('routes')
   page.locator('[data-do=route]').first.click()
   if w<=780:page.locator('#switchView').click()
   shot('route')
   if w<=780:page.locator('#switchView').click()
   page.locator('#special [data-do=reset]').click()
   page.locator('#filterButton').click();shot('filter')
   page.locator('#fGroup').select_option('N');page.locator('#fRating').select_option('4.6')
   page.locator('#panel [type=submit]').click()
   shot('filtered')
   page.close()
  b.close()
if __name__=='__main__':
 verify(sys.argv[1],[tuple(map(int,n.split('x'))) for n in sys.argv[2:] if 'x' in n],run='run' in sys.argv)
