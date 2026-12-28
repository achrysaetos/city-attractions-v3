from playwright.sync_api import sync_playwright
from pathlib import Path
from urllib.parse import parse_qs,urlparse,unquote
import sys,os,csv,io,json,math,re,traceback
def records(s):return list(csv.DictReader(io.StringIO(s.lstrip('\ufeff'))))
def test(path,widths=(1440,390),extra=True):
 body=Path(path).read_text()
 results=Path('checks')
 files=Path('checks/exports');files.mkdir(exist_ok=True,parents=True)
 content=json.loads(body.split('<script id="data" type="application/json">')[1].split('</script>')[0])
 expected={k:json.loads(Path('release/'+k+'_final.json').read_text()) for k in content['cities']}
 savedfile=files/'roundtrip.csv'
 with sync_playwright() as pl:
  b=pl.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
  for w in widths:
   mob=w<=780
   h={320:640,360:740,390:844,412:892,768:980,820:1024,1180:856,1440:900,1600:925,1366:768}.get(w,780)
   page=b.new_page(viewport={'width':w,'height':h},device_scale_factor=1,offline=True,accept_downloads=True)
   errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.set_default_timeout(5000)
   page.set_content(body)
   by=page.locator;click=page.click;ev=page.evaluate
   sel=lambda key:'#row-'+key+' .opener'
   def shot(name):
    page.wait_for_timeout(350);page.screenshot(path=str(results/f'test-{w}-{name}.png'))
   def download(q,target):
    with page.expect_download() as pending:click(q)
    download=pending.value
    download.save_as(target)
    return records(target.read_text())
   def city(c):
    if by('#cityPicker').is_visible():
     click('#cityPicker');click('#panel [data-do=city][data-key="'+c+'"]')
    else:click('#citytabs [data-do=city][data-key="'+c+'"]')
   def size():return by('#items .place').count()
   def detailcheck(p):
    assert by('#placeHeading').inner_text()==p['name'],(p['key'],by('#placeHeading').inner_text(),p['name'])
    assert by('#details .act a').nth(1).get_attribute('href')==p['url']
    found=by('#details .act a').first.get_attribute('href')
    want=p['amap'] or p['maps']
    assert parse_qs(urlparse(found).query)==parse_qs(urlparse(want).query),(p['key'],found,want)
    assert by('#details .more .srow').count()==len(p['sources'])
    assert by('#details .caution').count()==int(p['different'] or p['second'])
    assert ev("document.getElementById('details').scrollWidth<=document.getElementById('details').clientWidth+1"),p['name']
    click('#details .more summary')
    assert len(by('#details .srow a').all())==len(p['sources'])
   def bounds():
    return ev('''()=>{const a=['mast','heading','context','resultTools','finder','summary','aboutButton','items','rail'];
    const z=a.filter(i=>$(i).scrollWidth>$(i).clientWidth+2);
    const hidden=$('citytabs').offsetWidth===0;
    if(!hidden&&$('citytabs').getBoundingClientRect().right>$('aboutButton').getBoundingClientRect().left)z.push('tabs');
    if($('hCity').getBoundingClientRect().right>$('walkButton').getBoundingClientRect().left)z.push('heading_overlap');
    return z}''')
   try:
    page.wait_for_timeout(320)
    assert size()==len(expected['sh']) and ev('code')=='sh'
    print('size',w,h,len(expected),'cities',flush=True)
    for c,r in expected.items():
     city(c)
     page.wait_for_timeout(75)
     assert size()==len(r)
     assert ev('code')==c and ev('meta.city')==content['cities'][c]['meta']['city']
     if bounds():print('wide',w,c,bounds(),flush=True)
     missing=ev('''()=>all.filter(p=>p.rank&&!document.querySelector('#row-'+p.key)).length''')
     assert missing==0
     assert ev('''()=>all.filter(p=>p.rank&&(Math.abs(score(p,.15)-p.score)>1e-7||p.proof[0].rating!==p.rating||p.proof[0].reviews!==p.reviews)).length''')==0
     assert ev('''()=>all.every(p=>p.positions.length===41 && p.rank && positionAt(p,.15)===p.rank)''')
     assert ev('''()=>meta.keep.every((n,i)=>all.filter(p=>p.rank&&score(p,i/100)+1e-12>=p.cut).length===n)''')
     if c in ['ty','tw','sh','hk','sg'] and (extra or c=='hk'):
      if mob:click('#switchView')
      shot(c)
      if mob:click('#switchView')
     if not extra:continue
     by('#sorting').select_option('station')
     view=content['cities'][c]['stations']
     s=next(x for x in view if x[2]and x[4] and len(x[2])>=3 and len(x[4])>=2 and '('not in x[2])
     field=by('#railFind')
     field.fill(s[4]);assert by('#railOptions .choice').count()>=1,(c,s)
     field.fill(s[2]+' Station')
     assert by('#railOptions .choice').count()>=1,(c,s)
     click('#panel [data-do=dismiss]');page.wait_for_timeout(60)
     assert by('#sorting').input_value()=='rank'
     first=next((p for p in r if p['different']),r[0])
     click(sel(first['key']));detailcheck(first)
     assert ev("document.querySelector('#details .wCase.current b').textContent==='#'+fmt(selected.rank)")
     if c in ['sh','ky']:
      by('#details .checkWeight').scroll_into_view_if_needed();shot(c+'-comparison')
     if c in ['hk','ty','tw']:shot(c+'-details')
     click('#details [data-do="mark"]')
     if mob:
      click('#details [data-do="viewPoint"]')
      assert ev('document.body.classList.contains("showmap")')
      click('#details [data-do="viewPoint"]')
     else:click('#details [data-do="close"]')
     click('[data-do=quick][data-key=first]');assert size()==sum(x['pick']for x in r)
     click('[data-do=quick][data-key=all]');assert size()==len(r)
     click('#filterButton');by('#fEvidence').select_option('agree')
     click('#settings [type="submit"]')
     assert size()==sum(p['verified'] for p in r)
     click('#applied [data-do=reset]')
     for fld,v,fn in [('fEvidence','stable',lambda p:p['stable']),('fGuard','second',lambda p:p['second']),('fTest','L',lambda p:p['test']=='L'),('fGuard','sensitive',lambda p:bool(p['tick'])),('fGuard','resilient',lambda p:not p['tick']),('fGuard','certain',lambda p:p['stable']and not p['different']and not p['second']and not p['roundrisk']and p['robust']and not p['tick'])]:
      click('#filterButton');by('#'+fld).select_option(v);click('#settings [type="submit"]')
      assert size()==sum(fn(p)for p in r),(c,fld,v)
      click('#applied [data-do=reset]')
     if len(content['cities'][c]['meta']['routes'])<3:continue
     click('#walkButton');assert by('#panel [data-do=route]').count()==len(content['cities'][c]['meta']['routes'])
     click('#panel [data-do=route][data-key="2"]')
     assert ev('visible.map(x=>x.key)')==content['cities'][c]['meta']['routes'][2]['ids']
     if c in ['ty','tw','sg']:
      if mob:click('#switchView')
      shot(c+'-route')
      if mob:click('#switchView')
     click('#special [data-do=reset]')
     assert not errors,errors
     print('ok',w,c,ev('saved.size'),flush=True)
    if not extra:
     if errors:raise AssertionError(errors)
     page.close();continue
    city('sh')
    by('#search').fill('The Bund');assert size()>0
    by('#search').fill('')
    assert size()==len(expected['sh'])
    by('#sorting').select_option('station')
    by('#railFind').fill('南京东路站')
    shot('stations')
    by('#railFind').press('Enter')
    assert ev('state.order==="near"&&state.near.isRail&&state.near.name==="East Nanjing Road"')
    assert ev('visible.slice(1).every((p,i)=>dist(p,state.near)>=dist(visible[i],state.near))')
    if mob:click('#switchView')
    shot('around')
    if mob:click('#switchView')
    near=download('#export',files/f'near-{w}.csv')
    assert len(near)==len(expected['sh']) and all(x['Distance origin']=='East Nanjing Road station' for x in near)
    assert abs(float(near[0]['Distance from selected point (m)'])-ev('dist(visible[0],state.near)'))<.51
    sub=ev('visible.filter(p=>dist(p,state.near)<=1000).map(p=>p.rank).sort((a,b)=>a-b)')
    click('#special [data-do=distanceLimit]')
    assert ev('state.radius&&state.order==="rank"&&state.near.isRail')
    assert ev('visible.map(p=>p.rank)')==sub
    shot('walkRadius')
    by('#sorting').select_option('reviews')
    assert size()==len(sub) and ev('visible.slice(1).every((p,i)=>p.reviews<=visible[i].reviews)')
    click('#special [data-do=distanceLimit]')
    assert size()==len(expected['sh']) and ev('state.order==="near"&&!state.radius')
    click('#special [data-do=findStation]');by('#railFind').fill('xujiahui')
    click('#railOptions .choice >> nth=0');assert ev('state.near.name')=='Xujiahui'
    click('#applied [data-do=reset]')
    by('#search').fill('豫园');assert by('#row-c75615').count()
    by('#search').fill('Definitely-Not-A-Real-Place');assert not size()
    click('#listfoot [data-do=reset]');assert size()==len(expected['sh'])
    click(sel('c75611'));click('#details [data-do=near]')
    assert by('#items li').first.get_attribute('id')=='row-c75611'
    assert ev('visible.slice(1).every((p,i)=>dist(p,state.near)>=dist(visible[i],state.near))')
    click('#applied [data-do=reset]')
    by('#sorting').select_option('reviews')
    assert ev('visible.slice(1).every((p,i)=>p.reviews<=visible[i].reviews)')
    by('#sorting').select_option('rating')
    assert ev('visible.slice(1).every((p,i)=>p.rating<=visible[i].rating)')
    by('#sorting').select_option('score')
    click('#panel [data-do=dismiss]');page.wait_for_timeout(40)
    assert by('#sorting').input_value()=='rating'
    by('#sorting').select_option('score')
    for val in ['0','0.4','0.2','0.25','0.11']:
     by('#weight').fill(val)
     assert by('#weightImpact').inner_text().startswith(str(ev("meta.keep[wIndex("+val+")]"))+' of')
    shot('balance')
    click('#settings [type=submit]')
    assert ev('state.w===.11 && state.order==="score" && visible.slice(1).every((p,i)=>score(p,.11)<=score(visible[i],.11))')
    cc=download('#export',files/f'custom-{w}.csv')
    assert len(cc)==len(expected['sh']) and all(row['Custom weight']=='0.11' for row in cc)
    assert math.isclose(float(cc[2]['Custom score']),ev('score(visible[2],.11)'),abs_tol=.000005)
    assert cc[0]['Atlas ID']==ev('visible[0].uid')
    assert [int(p['Position at custom weight']) for p in cc]==ev('visible.map(p=>positionAt(p,.11))')
    assert all(x['Rank']==x['Position at 0.15'] for x in cc)
    mid=cc[19]['Atlas ID'].split('-')[1]
    click(sel(mid));click('#details summary')
    assert by('#details .wCase').count()==4
    assert by('#details .wCase.current b').inner_text()=='#'+cc[19]['Position at custom weight']
    by('#details .checkWeight').scroll_into_view_if_needed()
    shot('customDetail')
    click('#details [data-do=balance]')
    assert by('#panel #weight').input_value()=='0.11'
    click('#panel [data-do=normalWeight]');assert by('#panel #weight').input_value()=='0.15'
    click('#panel [data-do=dismiss]');page.wait_for_timeout(60)
    if by('#details').is_visible():click('#details [data-do=close]')
    click('#applied [data-do=reset]')
    click('#savedTop');shot('saved')
    num=ev('saved.size');assert num==len(expected)
    rr=download('[data-do=saveCSV]',savedfile)
    assert len(rr)==num
    click('[data-do=savedHere]')
    assert size()==1
    click('#applied [data-do=reset]')
    click('#savedTop')
    click('#savedList [data-do=unsave] >> nth=0')
    assert ev('saved.size')==num-1
    by('#readSaved').set_input_files(str(savedfile))
    page.wait_for_selector('#panel [data-do=confirmImport]')
    shot('import')
    click('#panel [data-do=confirmImport]')
    assert ev('saved.size')==num
    by('#readSaved').set_input_files({'name':'invalid.csv','mimeType':'text/csv','buffer':b'name,url\r\nunknown,=1+2\r\n'})
    page.wait_for_timeout(100)
    assert 'ID column first' in by('#panelBody').inner_text()
    click('#panel [data-do=dismiss]')
    click('#aboutButton');assert 'Second look' in by('#panelBody').inner_text()
    click('#panel [data-do=credits]');assert 'OpenStreetMap' in by('#panelBody').inner_text()
    click('#panel [data-do=dismiss]')
    if mob:click('#switchView')
    page.wait_for_timeout(400)
    x=ev('V.z')
    click('#mapTools [data-do=zoomIn]');assert ev('V.z')>x
    click('#mapTools [data-do=zoomOut]')
    click('#mapTools [data-do=fit]');page.wait_for_timeout(430)
    assert ev('all.filter(p=>p.rank).every(inView)')
    click('#mapTools [data-do=homeMap]')
    click('#viewOnly')
    page.wait_for_timeout(380)
    assert ev('visible.length===pool.filter(inView).length && visible.length<=all.length')
    click('#viewOnly')
    page.wait_for_timeout(170)
    assert size()==len(expected['sh'])
    single=ev('''()=>marks.filter(m=>m.points.length===1&&m.x>25&&m.x<V.w-88&&m.y>90&&m.y<V.h-120).map(m=>[m.x,m.y,m.points[0].key])[0]''')
    if single:
     x,y,k=single
     page.locator('#canvas').click(position=dict(x=x,y=y))
     assert ev('selected?.key')==k
     click('#details [data-do=close]')
    page.keyboard.press('Escape')
    assert not errors,errors
    print('complete',w,'saved',num,'point',single,flush=True)
   except Exception as e:
    print('ERROR',str(e)[:600],errors,flush=True)
    shot('error')
    raise
   page.close()
  b.close()
if __name__=='__main__':test(sys.argv[1],list(map(int,[a for a in sys.argv[2:]if a.isdigit()])) or [1440,390],'quick' not in sys.argv)

