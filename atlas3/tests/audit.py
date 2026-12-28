"""Test the released audit as a downloaded, fully local browser file."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,re
dest=Path('qa/audit');dest.mkdir(exist_ok=True)
path=Path(sys.argv[1] if len(sys.argv)>1 else 'builds/Coverage.html')
fast='--first'in sys.argv
def audit(b,w,h):
 p=b.new_page(viewport={'width':w,'height':h},device_scale_factor=1,offline=True)
 p.set_default_timeout(11000)
 warnings=[];web=[]
 p.on('pageerror',lambda e:warnings.append(str(e)))
 p.on('request',lambda r:web.append(r.url) if r.url.startswith('http') else None)
 p.set_content(path.read_text(),timeout=55000)
 p.evaluate("document.fonts.ready")
 js=p.evaluate
 def checkdim():
  assert js('document.documentElement.scrollWidth<=innerWidth+1'),(w,js('document.documentElement.scrollWidth'))
 def snap(k):
  if w in (390,1380):p.screenshot(path=dest/f'{w}-{k}.png')
 assert not warnings,warnings
 total=js('rows.length');assert total>37000
 assert js("lookup.size===rows.length"),'ID collision'
 assert js("[...document.querySelectorAll('[data-k]')].length===18 && [...document.querySelectorAll('[data-k]')].every(el=>lookup.has(el.dataset.k))")
 assert js("rows.every(x=>x[8].every(q=>q[3].startsWith('https:')||q[3].startsWith('http:')))")
 checkdim();snap('cover')
 sel=js("rows.filter(x=>x[3]===0).length")
 if not fast:
  obj=json.load(open('builds/proofs/guide-data.json'));assert sel==sum(1 for r in obj['places'] if r['z'])
 for name in ['selected','notable','visitor','low','close','dissent','unresolved','pin','scope','unmatched','fragile','spread','lone','strong','revised','removed']:
  p.locator('#mode').select_option(name);assert js('active.length>0 && active.every(x=>modes[$("mode").value][1](x))'),name
  checkdim()
 p.locator('#reset').click()
 p.locator('#term').fill('浅草');p.wait_for_timeout(350)
 assert js("active.length>3"),'JP'
 p.locator('#term').fill('Taipei 101');p.wait_for_timeout(350)
 assert js('active.some(x=>x[3]===0)&&active.some(x=>x[3]!==0)'),'separate verdicts'
 js('focusList()')
 p.locator('details.record').first.locator('summary').click()
 assert p.locator('details.record').first.evaluate('(e)=>e.open')
 checkdim();snap('result')
 p.locator('button[data-k="os-c10524207"]').click()
 assert js('active.length===1&&active[0][0]==="os-c10524207"') and p.locator('.record[open]').count()==1
 p.locator('[data-peer]').first.click()
 assert js('active.length===13 && active.every(x=>x[2]==="A" && x[0].startsWith("os-")&&x[3]===0)')
 p.locator('#pages [data-step="1"]').click()
 assert js('page===1') and p.locator('details.record').count()==3
 p.locator('#pagefoot [data-step="-1"]').click()
 assert js('page===0') and p.locator('details.record').count()==10
 p.locator('#reset').click();p.locator('[data-mode=notable]').click()
 p.locator('#city').select_option('sh');p.locator('#type').select_option('A')
 assert js("active.length>0 && active.every(x=>x[11]>=2&&x[3]!==0&&x[0].startsWith('sh-')&&x[2]==='A')")
 p.locator('details.record').first.locator('summary').click();p.locator('[data-criteria]').first.click()
 assert p.locator('#cutoffs[open] tbody tr').count()==20
 checkdim()
 p.locator('#reset').click()
 assert js('active.length===rows.length')
 p.locator('[data-check=repeats]').click()
 assert js('active.length===50 && active.every(x=>data.alternatives[x[0]])')
 p.locator('details.record summary').first.click()
 destid=p.locator('details.record[open] [data-alt]').first.get_attribute('data-alt')
 p.locator('details.record[open] [data-alt]').first.click()
 assert js('active.length===1 && active[0][3]===0 && active[0][0]')==destid
 p.locator('#reset').click()
 checkdim()
 assert not warnings and not web,(warnings,web)
 print(w,total,sel,'verified',flush=True)
 p.close()
with sync_playwright()as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 for w,h in [(1380,970),(390,844),(320,710),(815,963)]:
  audit(b,w,h)
 b.close()
