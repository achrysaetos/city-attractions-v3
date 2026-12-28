from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,json,os,traceback
def go(file,w,h,folder,p,alltests):
 print(file,w,h,flush=True)
 errors=[]
 pg=p.new_page(viewport=dict(width=w,height=h),device_scale_factor=1,offline=True)
 pg.set_default_timeout(3200)
 pg.on('pageerror',lambda e:(errors.append(str(e)[:250]),print('pageerror',e,flush=True)))
 pg.on('console',lambda m:print(m.type,m.text[:188],flush=True)if m.type=='error'else None)
 pg.set_content(file.read_text());pg.wait_for_timeout(480)
 def shot(label):
  pg.wait_for_timeout(310);pg.screenshot(path=str(folder/(str(w)+label+'.png')))
 def click(sel):pg.locator(sel).first.click()
 js=pg.evaluate
 print(pg.title(),js("[document.querySelectorAll('#items li').length, document.querySelector('#mapCount').textContent]"),flush=True)
 shot('landing')
 print('widths',js("[...document.querySelectorAll('#quick button')].map(e=>[e.textContent.trim(),e.clientWidth-e.scrollWidth])"),flush=True)
 if alltests:
  click('#quick [data-key=A]');click('#items .opener');shot('area')
  click('#details details.more:not(.links) summary')
  pg.locator('.scoreMath').scroll_into_view_if_needed()
  shot('evidence');pg.keyboard.press('Escape')
  click('#filterButton');shot('filters')
  pg.locator('#fGroup').select_option('F')
  pg.locator('#fRating').select_option('4.5')
  click('#settings button[type=submit]');shot('food')
  click('#walkButton');shot('walks');click('#panel [data-do=route]')
  if w<=780:click('#switchView')
  shot('route')
  if w<=780:click('#switchView')
  click('#special [data-do=reset]');click('#aboutButton')
  click('#panelBody .threshold summary');shot('method')
 print('errors',errors,flush=True)
 assert not errors
 pg.close()
if __name__=='__main__':
 dest=Path('qa/ui');dest.mkdir(exist_ok=True)
 with sync_playwright()as p:
  b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
  for shape in sys.argv[2:]:
   if 'x'not in shape:continue
   w,h=(int(x)for x in shape.split('x'))
   go(Path(sys.argv[1]),w,h,dest,b,'all'in sys.argv)
  b.close()
