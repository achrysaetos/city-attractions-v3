from playwright.sync_api import sync_playwright
from pathlib import Path
import csv,json
from urllib.parse import parse_qs,urlsplit,unquote
def run():
 fp=Path('../outputs/city-atlas-revised/City-Atlas.html')
 source=fp.read_text()
 places={p['Atlas ID']:p for p in csv.DictReader(open('kit2/All ranked places.csv',encoding='utf-8-sig'))}
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
  for width,height in [(320,680),(1440,900)]:
   page=browser.new_page(viewport={'width':width,'height':height},device_scale_factor=1,offline=True)
   errs=[];page.on('pageerror',lambda err:errs.append(str(err)))
   page.set_content(source);page.evaluate('document.fonts.ready')
   total=0;seen=set()
   def compare(u,v):
    assert urlsplit(u).netloc==urlsplit(v).netloc,(u,v)
    assert unquote(urlsplit(u).path)==unquote(urlsplit(v).path),(u,v)
    assert parse_qs(urlsplit(u).query)==parse_qs(urlsplit(v).query),(u,v)
   for c in page.evaluate('codes'):
    page.evaluate('(c)=>newCity(c)',c)
    data=page.evaluate("""()=>{
     let result=[];
     for (let p of all){
      showDetails(p);
      const el=$('details');
      el.querySelector('.more').open=true;
      const text=el.textContent;
      let problems=[];
      for(let val of [p.name,p.addr,p.note,p.why,p.native,p.pinnote,p.tabelog?.[1]?.toFixed(2)]){
       if(val&&!text.includes(val))problems.push('missing '+val)
      }
      if(el.scrollWidth>el.clientWidth+1)problems.push('horizontal overflow '+el.scrollWidth);
      if(el.scrollHeight<el.clientHeight-1)problems.push('bad height');
      const mapURL=el.querySelector('.act a').href;
      const pairs=[...el.querySelectorAll('.listed .srow a')].map(a=>a.href);
      const visited=[...el.querySelectorAll('.fact a')].find(a=>a.textContent==='Visitor information')?.href||'';
      result.push([p.key,problems,mapURL,pairs,visited]);
     }
     return result;
    }""")
    for key,issues,url,pairs,visitor in data:
     who=f'{c}-{key}'
     x=places[who]
     assert who not in seen
     seen.add(who)
     if issues:print('issues',who,width,issues,flush=True)
     compare(url,x['Map'])
     assert bool(visitor)==bool(x['Visitor information'])
     if visitor:compare(visitor,x['Visitor information'])
     roles=['Source link','Source link 2','Source link 3','Source link 4']
     target=[x[u] for u in roles if x[u]]
     assert len(target)==len(pairs)
     for a,b in zip(pairs,target):compare(a,b)
     total+=len(pairs)
    print('done',width,c,len(data),flush=True)
    if c=='ty':
     page.evaluate("()=>{showDetails(all.find(p=>p.key==='c33520802'))}")
     page.screenshot(path=f'checks/cityall-{width}-Asakusa.png')
   assert set(places)==seen and total==2200 and not errs,errs
   page.close()
   print('all addresses, guide reasons, map destinations and rating links',width,len(seen),total,flush=True)
  browser.close()
if __name__=='__main__':run()
