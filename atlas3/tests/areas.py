"""Confirm neighbourhood notes have separate evidence, no added rank, and a valid walk in the same city."""
from playwright.sync_api import sync_playwright
import sys
from pathlib import Path
def run(b,w,h):
 p=b.new_page(offline=True,viewport={'width':w,'height':h})
 p.set_default_timeout(6500)
 errors=[];net=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('request',lambda r:net.append(r.url) if r.url.startswith('http') else None)
 p.set_content(Path(sys.argv[1]).read_text())
 js=p.evaluate
 def ck(k):p.locator(k).first.click()
 def snap(n):
  p.wait_for_timeout(120);p.screenshot(path=f'qa/notes/area-{n}-{w}.png')
 def check(s):assert js(s),(w,s,errors)
 def width():
  issues=js('[...document.querySelectorAll("#panelBody,#panel,.areaLink,#contextQuery,.areaNote,.areaSources,body")].filter(e=>e.scrollWidth>e.clientWidth+2).map(e=>[e.tagName,e.className,e.clientWidth,e.scrollWidth])')
  assert not issues,(w,issues[:3])
 n=0
 for city in js('codes'):
  js('c=>newCity(c)',city)
  if not js('!!meta.contexts?.length'):continue
  n+=js('meta.contexts.length')
  check('meta.contexts.every(item=>item.walks.length&&item.walks.every(i=>meta.routes[i].ids.every(k=>atlas.lookup.has(k)))&&item.links.length&&!atlas.lookup.has(item.k))')
  ck('#quick [data-key="A"]')
  check('visible.length===meta.distribution.A')
  ck('#special button.areaLink')
  check('panelMode==="areas"&&document.querySelectorAll(".areaNote").length===meta.contexts.length')
  js('document.querySelectorAll("#areaNotes details").forEach(e=>e.open=true)')
  check('[...document.querySelectorAll("#areaNotes a")].every(a=>a.href.startsWith("http")&&a.rel.includes("noopener"))')
  width()
  p.fill('#contextQuery','<b title="hello">')
  check('!document.querySelector("#areaNotes b")&&!document.querySelector(".areaNote")')
  p.fill('#contextQuery',js('meta.contexts[0].name'))
  check('document.querySelector(".areaNote").open')
  ck('#areaNotes .areaWalks button')
  check('state.route===meta.contexts[0].walks[0]&&visible.length===meta.routes[state.route].ids.length&&document.querySelectorAll("#items .place").length===visible.length')
 js("newCity('sg')")
 ck('#walkButton')
 ck('[data-do=areas]')
 snap('index')
 p.fill('#contextQuery','小印度')
 snap('note')
 ck('.areaSources summary')
 check('document.querySelectorAll(".areaSources li a").length>=10')
 width();snap('source')
 ck('.areaWalks button')
 check("meta.routes[state.route].title==='Little India in the morning'")
 snap('route')
 js("newCity('os')")
 p.fill('#search','Amemura')
 ck('button[data-do=findArea]')
 check('document.querySelector(".areaNote[open] summary").textContent.includes("Amerikamura")')
 ck('.areaWalks button')
 check("meta.routes[state.route].title==='West of the arcade'")
 js("newCity('hk')")
 p.fill('#search','Temple Street')
 width();snap('search')
 check("visible.length&&visible.every(v=>v.searchable.includes('temple street'))")
 count=js('visible.length')
 ck('[data-do=loose]')
 check("state.loose")
 assert js("visible.length")>count
 ck('[data-do=loose]')
 assert js("visible.length")==count
 ck('[data-do=findArea]')
 check("document.querySelectorAll('.areaNote').length===2")
 js("newCity('sh')")
 for s,key in [('武康大樓','c10559490'),('上海天文館','c69572753'),('Shanghai Tianwen Guan','c69572753'),('外灘','c75611')]:
  p.fill('#search',s)
  assert js('k=>visible.some(p=>p.key===k)',key),(s,key,errors)
 assert not net and not errors,(net,errors)
 print(w,n,'area notes validated',flush=True)
 p.close()
with sync_playwright()as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 for w,h in [(390,844),(1432,875),(327,699),(870,806)]:run(b,w,h)
 b.close()
