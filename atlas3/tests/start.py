from playwright.sync_api import sync_playwright
from pathlib import Path
import re,json
art=Path('documentation/START.html').read_text()
app=json.loads(Path('builds/City-Atlas.html').read_text().split('<script id="data" type="application/json">')[1].split('</script>')[0])
real={q['uid'] for z in app['cities'].values()for q in z['rows']}
checked=0
for h in re.findall(r'href="City-Atlas.html#([^"]+)"',art):
 assert (h.replace('/','-')in real) if '/'in h else h in app['cities']
 checked+=1
assert checked==18
with sync_playwright()as px:
 b=px.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 for w,h in [(1380,960),(390,880),(320,780),(845,950)]:
  p=b.new_page(offline=True,viewport={'width':w,'height':h})
  errors=[];net=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.on('request',lambda r:net.append(r.url) if r.url.startswith('http')else None)
  p.set_content(art,timeout=40000)
  p.evaluate('document.fonts.ready')
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),w
  assert p.locator('svg.basemap').count()==9
  assert p.evaluate('[...document.querySelectorAll("svg.basemap")].every(s=>s.querySelectorAll("circle").length>3)')
  assert set(p.evaluate('people.map(x=>x.r[0])'))==real
  if w in (1380,390):p.screenshot(path='qa/audit/start-'+str(w)+'.png')
  for term,city in [('Taipei 101','tw'),('清水寺','ky'),('Bund','sh'),('TemPle of Heaven','bj'),('w126916','ty')]:
   p.locator('#find').fill(term);urls=p.locator('#results a').evaluate_all('arr=>arr.map(a=>a.getAttribute("href"))')
   assert any(u.startswith('City-Atlas.html#'+city+'/')for u in urls),(w,term,urls[:3])
   assert all(u.split('#')[1].replace('/','-')in real for u in urls)
  p.locator('#find').press('ArrowDown')
  assert p.evaluate('document.activeElement.tagName')=='A'
  p.keyboard.press('Escape')
  assert not p.locator('#results').is_visible()
  p.locator('#find').fill('nothere1869121')
  assert p.locator('#results a').first.get_attribute('href')=='Coverage.html#lookup'
  assert not errors and not net
  print(w,'Start page OK',flush=True)
  p.close()
 b.close()
