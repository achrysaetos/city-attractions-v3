from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,traceback
content=Path(sys.argv[1]).read_bytes()
url='https://city-atlas.example/check'
sizes=[(320,640),(360,740),(390,844),(412,892),(768,980),(781,600),(820,1024),(930,540),(970,1070),(993,615),(1120,680),(1140,780),(1180,856),(1198,700),(1234,734),(1366,768),(1440,900),(1600,925),(1920,1080)]
with sync_playwright() as lib:
 b=lib.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 page=b.new_page(viewport={'width':1440,'height':900},offline=True,accept_downloads=True,reduced_motion='reduce')
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_default_timeout(5500)
 page.route('**/*', lambda route:route.fulfill(status=200,content_type='text/html; charset=utf-8',body=content) if route.request.url==url else route.abort())
 by,click,ev=page.locator,page.click,page.evaluate
 page.goto(url+'#sh/c75611')
 print(ev('[code,location.hash,selected?.name,canSave]'))
 assert ev('selected?.name')=='The Bund'
 click('#details .save');assert ev('saved.has(selected.uid)&&canSave')
 page.reload()
 assert ev('selected?.name')=='The Bund'
 assert ev('saved.has(selected.uid)')
 assert by('#details .save').get_attribute('aria-pressed')=='true'
 print('Reopened the saved selection at the same test origin while offline.',flush=True)
 click('#details .save')
 assert ev('saved.size')==0
 click('#details [data-do=close]')
 bad=[]
 for w,h in sizes:
  page.set_viewport_size({'width':w,'height':h})
  page.wait_for_timeout(140)
  ev('select(all[86])')
  if w<781:click('#details [data-do=viewPoint]')
  click('#details summary')
  page.wait_for_timeout(130)
  ev("$('details').scrollTop=$('details').scrollHeight")
  page.wait_for_timeout(90)
  issues=ev('''()=>{
     const d=$('details'),r=d.getBoundingClientRect(),m=$('canvas').getBoundingClientRect(),q=position(selected);
     const x=m.left+q.x,y=m.top+q.y, t=d.querySelector('.detailtop').getBoundingClientRect(),z=[];
     if(x>r.left-16&&y>r.top-16)z.push(['pin under card',x,y,r.left,r.top]);
     if(x<m.left+12||y<m.top+64)z.push(['pin out',x,y]);
     if(t.top<r.top-1||t.top>r.top+6)z.push(['sticky',t.top,r.top]);
     if(d.scrollWidth>d.clientWidth+1||document.body.scrollWidth>innerWidth+1)z.push('overflow');
     if(document.elementFromPoint(x,y)!==canvas)z.push(['obscured pin',document.elementFromPoint(x,y)?.id]);
     const button=d.querySelector('[data-do=close]'),a=button.getBoundingClientRect();
     if(!button.contains(document.elementFromPoint(a.left+a.width/2,a.top+a.height/2)))z.push('close button');
     return z
   }''')
  if issues:bad.append([w,h,issues])
  print(w,h,issues,flush=True)
  if issues or w in [320,390,820,993,1180,1198,1440]:
   page.screenshot(path='checks/screen-'+str(w)+'.png')
  click('#details [data-do=close]')
  if w<781:click('#switchView')
 page.close();b.close()
 assert not errors and not bad,(errors,bad)
 print('Sticky controls, marker visibility, deep links and saved places OK',flush=True)
