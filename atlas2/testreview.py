from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,os,re,json
from matched import process
pairdata,_=process()
def test(source,widths):
 html=Path(source).read_text()
 with sync_playwright() as pl:
  b=pl.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
  for w in widths:
   page=b.new_page(viewport={'width':w,'height':945 if w>750 else 812},device_scale_factor=1,offline=True)
   errs=[];page.on('pageerror',lambda x:errs.append(str(x)))
   page.set_default_timeout(4000)
   page.set_content(html,timeout=20000)
   ev=page.evaluate;click=page.click;by=page.locator
   assert not errs,errs
   assert ev('document.documentElement.dataset.ready')=='yes'
   ev('document.fonts.ready')
   def shot(n):
    page.screenshot(path=f'checks/review-{w}-{n}.png')
   def fit():
    return ev('document.documentElement.scrollWidth<=innerWidth+2')
   assert fit(),(w,ev('document.documentElement.scrollWidth'))
   shot('top')
   if w==1440:
    results=ev("""()=>codes.map(c=>{
     pick(c);
     const all=codes.length;
     const counts=h=>{const checks=scored.map(x=>[x,evaluate(x,h)]);return [checks.filter(([x,e])=>e.passes).length,checks.filter(([x,e])=>x.rank&&e.passes).length]};
     const w=[0,10,15,20,30,40].map(i=>counts({...defaults,w:i/100}));
     const before=counts({...defaults,allow:false});
     const lose=Object.fromEntries(Object.keys(m.loss).map(k=>[k,m.size-counts({...defaults,remove:k})[1]]));
     const num={minus:0,plus:0,second:0,new:0,pairedloss:0,pairedgain:0,pairedkept:0};
     for(const k of Object.keys(num))num[k]=dict(rows,x=>keep(x,k));
     for(let i=0;i<m.samples.length;i++){setExample(i);const x=codeIndex.get(m.samples[i][0]);visit(x.id);if($('modalTitle').textContent!==x.n)throw Error(x.id);$('dialog').close()}
     return {c,w,before,lose,num}
    })""")
    for data in results:
     c=data['c'];a=json.load(open(f'release/{c}.dossier.json'))['meta']
     assert data['before']==[a['strictFull'],a['strict']]
     for q,k in enumerate([0,10,15,20,30,40]):assert data['w'][q]==[a['sens'][str(k)][k1]for k1 in ['qual','keep']]
     assert data['lose']=={k:v[1]for k,v in a['loss'].items()},(c,data['lose'],a['loss'])
     assert data['num']==dict(minus=a['tickDown'],plus=a['tickUp'],second=a['second'],new=a['new'],pairedloss=pairdata[c]['lose'],pairedgain=pairdata[c]['gain'],pairedkept=pairdata[c]['gainRanked'])
     print('ok',c,str(data['num']),flush=True)
    ev('pick("sh")')
   click('#pairHeading')
   ev("document.querySelector('#pairHeading').scrollIntoView({block:'center'})")
   assert by('#pairText .inline').count()==3
   assert fit()
   shot('pair')
   click('#pairText [data-act="pairedgain"]')
   assert ' of 10 records' in by('#tally').text_content()
   by('.record').first.click()
   assert 'Largest listing alone' in by('#body').inner_text()
   page.keyboard.press('Escape')
   click('#pairHeading')
   click('[data-act="clear"]')
   click('#challengeTitle')
   assert by('.probe').count()==8
   click('[data-check="1"]')
   assert by('.probe').count()==8 and '09' in by('.probe').first.text_content()
   page.select_option('#checkStatus','Gap')
   assert by('.probe').count()and 'pingtan'in by('.probe').first.text_content().lower()
   page.select_option('#checkStatus','')
   page.fill('#checkQ','Bund')
   assert by('.probe').count()and fit()
   ev("document.querySelector('#challengeTitle').scrollIntoView({block:'center'})")
   shot('checks')
   by('.probe [data-open]').first.click()
   assert 'bund' in by('#modalTitle').text_content().lower()
   page.keyboard.press('Escape')
   click('#challengeTitle')
   page.select_option('#ledgerCity','hk')
   page.fill('#q','Goldfish')
   assert by('.record').count() and 'Goldfish Street' in by('.record').first.text_content()
   by('.record').first.click();assert 'Goldfish' in by('#modalTitle').text_content()
   shot('proof')
   click('#body [data-act=method]');click('#body [data-open]');assert 'Goldfish' in by('#modalTitle').text_content()
   page.keyboard.press('Escape')
   page.fill('#q','t2514791')
   assert by('.record').count()and 'Hotel Icon' in by('.record').first.text_content()
   click('[data-act=clear]');click('[data-act=next]');click('[data-act=prev]')
   page.select_option('#ledgerCity','ty')
   ev("document.querySelector('#test').scrollIntoView()")
   shot('sim')
   assert ev('order[0].id')=='w476981'
   click('#bonus')
   print(w,'no bonus Tokyo',ev('order.slice(0,4).map(a=>a.n)'),flush=True)
   assert ev('changes')>0;click('[data-act=changes]');assert by('.record').count()
   shot('search')
   click('[data-act=reset]');assert not ev('changes')
   page.select_option('#remove','g');assert ev('changes')>0
   click('[data-act=reset]');click('[data-act=orders]');assert by('.moving').count()==ev('m.size')
   click('[data-act=orders]');click('[data-act=up]');assert by('.record').count()
   ev("document.querySelector('#coverage').scrollIntoView()");shot('scope')
   click('#grid button[data-city=sg]')
   assert by('#dest').text_content()=='Singapore'
   click('[data-act=example][data-i="3"]')
   click('#story [data-open]');page.keyboard.press('Escape')
   for loc in ('tw','bj','sh','sg','sz','os','hk','ty','ky'):
    page.select_option('#ledgerCity',loc);assert fit(),(w,loc)
   assert not errs,errs
   print('pass',w,flush=True)
   page.close()
  b.close()
if __name__=='__main__':test(sys.argv[1],list(map(int,sys.argv[2:]))or[1440,390])
