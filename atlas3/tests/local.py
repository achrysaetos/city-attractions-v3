from playwright.sync_api import sync_playwright
from pathlib import Path
import csv,sys,io
file=Path(sys.argv[1]).resolve()
with sync_playwright() as client:
 b=client.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 p=b.new_page(offline=True,viewport={'width':1320,'height':846},accept_downloads=True)
 p.set_default_timeout(8500)
 errors=[];net=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('request',lambda r:net.append(r.url) if r.url.startswith('http') else None)
 p.set_content(file.read_text())
 js=p.evaluate
 def click(a):p.locator(a).first.click()
 def dl(sel):
  with p.expect_download()as pending:click(sel)
  return list(csv.reader(io.StringIO(pending.value.path().read_text(encoding='utf-8-sig'))))
 assert js('code==="sh" && all.length===visible.length')
 assert js('meta.routes.every(r=>r.ids.every(k=>atlas.lookup.has(k)))')
 assert js('all.every(x=>x.map.startsWith("https://uri.amap.com/")&&x.proof[0].url.startsWith("http"))')
 print('Overview',js('[codes.length,meta.city,meta.size,meta.areas,meta.routes.length]'),flush=True)
 for k in 'ASFRE':
  click('#quick [data-key="'+k+'"]')
  assert js('k=>visible.length===meta.distribution[k]&&visible.every(p=>p.group===k)',k),k
 js('reset()')
 n=js('all.length')
 places=dl('#export');assert len(places)==n+1,len(places)
 p.locator('#search').fill('武康大楼')
 p.wait_for_function("visible.some(p=>p.key==='c10559490') && visible.length<12")
 click('#items [data-do=mark]')
 assert js('saved.has("sh-c10559490")')
 click('#savedTop')
 saved=dl('[data-do=saveCSV]');assert len(saved)==2 and saved[1][0]=='sh-c10559490',saved[0][:2]
 p.keyboard.press('Escape')
 click('#walkButton');click('#panel [data-do=route]');click('#special [data-do=saveRoute]')
 assert js('pool.every(x=>saved.has(x.uid))')
 assert not errors and not net,(errors,net)
 print('Verified embedded content, no network, filters, feature, bookmarks, export and walks',len(places)-1,'rows',flush=True)
 b.close()
