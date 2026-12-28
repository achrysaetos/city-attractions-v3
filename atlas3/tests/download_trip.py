"""Round-trip nine city itineraries from the extracted end-user files, offline."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import io,csv,sys
base=Path(Path('log/archive-scratch.txt').read_text().strip())/'City-Atlas'
atlas=(base/'City-Atlas.html').read_text()
launcher=(base/'START.html').read_text()
errors=[];network=[]
def show(s,width):
 p=b.new_page(offline=True,viewport={'width':width,'height':850},accept_downloads=True)
 p.set_default_timeout(11000)
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('request',lambda r:network.append(r.url)if r.url.startswith(('http:','https:'))else None)
 p.set_content(s,timeout=40000)
 p.evaluate("document.fonts.ready")
 return p
with sync_playwright() as engine:
 b=engine.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 for width in [1390,390]:
  home=show(launcher,width)
  targets=home.locator('article .first a').evaluate_all('a=>a.map(e=>[e.getAttribute("href").split("#")[1],e.textContent])')
  assert len(targets)==9
  plan=show(atlas,width)
  for h,name in targets:
   uid=h.replace('/','-',1)
   home.locator('#find').fill(uid)
   assert home.locator('#results a').first.get_attribute('href')=='City-Atlas.html#'+h
   plan.evaluate('h=>location.hash=h',h)
   plan.wait_for_function('id=>selected?.uid===id',arg=uid)
   assert plan.locator('#placeHeading').inner_text().strip()==name,(h,name,plan.locator('#placeHeading').inner_text())
   plan.locator('#details button.save').click()
   assert plan.evaluate('id=>saved.has(id)',uid)
   plan.locator('#details [data-do=close]').click()
  home.close()
  plan.locator('#savedTop').click()
  with plan.expect_download()as d:
   plan.locator('button[data-do=saveCSV]').click()
  content=d.value.path().read_bytes()
  rows=list(csv.DictReader(io.StringIO(content.decode('utf-8-sig'))))
  ids=[h.replace('/','-',1)for h,name in targets]
  assert [r['Atlas ID'] for r in rows]==ids
  plan.close()
  copy=show(atlas,width)
  copy.locator('#savedTop').click()
  copy.locator('#readSaved').set_input_files({'name':'my-trip.csv','mimeType':'text/csv','buffer':content})
  copy.locator('[data-do=confirmImport]').click()
  assert copy.evaluate('[...saved]')==ids
  assert copy.locator('#savedList li').count()==9
  copy.locator('#savedList li button[data-do=goSaved]').last.click()
  copy.wait_for_function('k=>selected?.uid===k',arg=ids[-1])
  copy.close()
  assert not errors and not network,(errors,network)
  print(width,'nine cities opened via fragments, all 9 saved, exported and restored in a fresh document. No network requests.',flush=True)
 b.close()

