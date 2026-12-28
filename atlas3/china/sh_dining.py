from public import *
pages=[
('https://www.fairmont.com/en/hotels/shanghai/fairmont-peace-hotel/dining/dragon-phoenix.restaurant.html','Canton|Shanghai|signature|menu|floor|view|speciality|prawn|crab|pork|dish|dining|cuisine'),
('https://www.fairmont.com/en/hotels/shanghai/fairmont-peace-hotel/dining/the-cathay-room.restaurant.html','terrace|signature|cuisine|Sunday|European|view|menu|roast|beef|French|lobster'),
('https://www.mandarinoriental.com/en/shanghai/pudong/dine/yong-yi-ting','Michelin|menu|Jiang|chef|river|pork|duck|shrimp|special|fish|crab|Huangpu'),
('https://www.mandarinoriental.com/en/shanghai/pudong/dine/fifty-8-grill','grill|French|menu|meat|meats|chef|beef|fish|dessert'),
('https://www.ritzcarlton.com/en/hotels/shasz-the-ritz-carlton-shanghai-pudong/dining/','FLAIR|AURA|Scena|Jin Xuan|cantonese|terrace|rooftop'),
('https://www.flairrooftopbarshanghai.com','pearl|rooftop|cocktail|stool|seat|reserve|outdoor|flair|Asian'),
('https://www.jinxuanchineserestaurantshanghai.com','chef|Cantonese|dim sum|seafood|dish|menu|duck|chicken|tea|fish'),
('https://www.shangri-la.com/shanghai/pudongshangrila/dining/restaurants/jade-on-36/','Chef|French|set menu|sauce|oyster|gastron|view|Pudong|three|Bund'),
('https://www.hilton.com/en/hotels/shawawa-waldorf-astoria-shanghai-on-the-bund/dining/','Long Bar|Grand Brasserie|Wai King Kok|Salon de Ville|Brunch|oyster|cocktail|tea|noodle|drinks'),
('https://www.editionhotels.com/shanghai/restaurants-and-bars/','Japanese|Italian|Restaurant|Tavern|Bund|YONE|Michelin|ROOF|Chef|brasserie'),
('https://www.peninsula.com/en/shanghai/hotel-fine-dining','Chef|Cantonese|Sir Elly|Yi Long|Dining|dishes|river|view|Bespoke|cocktail'),
('https://www.jean-georges.com/restaurants/china/shanghai/jean-georges','chef|French|menu|tasting|dishes|Shanghai|river|Bund'),
('https://www.jean-georges.com/restaurants/china/shanghai/mercato/','Italian|chef|pizza|place|dinner|menu|table|pasta'),
('https://www.mmbund.com/food/','cuisine|signature|chef|dessert|dish|family|wine|lemon|beef|foie|French|tuna'),
('https://www.mmbund.com/place/','Shanghai|bar|Bund|floor|dining|room|seat|restaurant'),
('https://www.davittorio.com/en/da-vittorio-shanghai.html','pasta|dining|chef|restaurant|seafood|Shanghai|Vittorio|Paccheri|Italian'),
('https://www.starbucksreserve.com/','Shanghai|Roastery|China'),
('https://www.hakkasan.com/shanghai/','Bund|duck|Cantonese|dish|menu|Shanghai|special|dumpling|dim sum'),
('https://www.waldorfastoriashanghai.com/','Long Bar|Wai King Kok|Salon de Ville|cocktail|historic|drink'),
('https://www.lego.com/zh-cn/stores/store/shanghai-disneytown','Disney|Shanghai|shang hai|store|上海|迪士尼'),
('https://www.lego.com/en-us/stores/store/disneytown','Disney|Shanghai|shang hai|store|上海|迪士尼'),
('https://www.swireproperties.com/en/portfolio/current-developments/hkri-taikoo-hui/','Nanjing|Taikoo|HKRI|building|retail|store|landmark|mall'),
('https://www.travelchinaguide.com/cityguides/shanghai/east-nanjing-road2.htm','Wing On|Yong|street|store|shopping|Daimaru|department|traditional|Nanjing|Wai'),
('https://www.travelchinaguide.com/attraction/shanghai/nanjing_road.htm','Wing On|Yong|store|Daimaru|department|traditional|Street|Nanjing'),
('https://www.uniqlo.cn/','上海|南京西路|旗舰店'),
('https://www.thebicestercollection.cn/shanghai-village/zh-CN/','上海|购物村|Shanghai|奥特莱斯'),
('https://www.legoland.com/','China|Shanghai')
]
def records(us,fn):
 j=json.loads(fn.read_text())if fn.is_file()else {}
 err=0
 for u,pattern in us:
  if u in j:continue
  try:
   r,t,d=get(u)
   if t is None:
    if r.status_code==503:err+=1
    else:err=0
    if r.status_code!=503:j[u]=dict(url=u,status=r.status_code)
    print(r.status_code,u,flush=True)
    if r.status_code==429 or err>=4:break
   else:
    err=0
    body=norm(' '.join(t.xpath('//body//text()[not(ancestor::script or ancestor::style)]')))
    headings=list(dict.fromkeys(norm(q.text_content()) for q in t.xpath('//h1|//h2|//h3') if re.search(pattern,q.text_content(),flags=re.I)))[:10]
    excerpts=[]
    end=-1
    for m in re.finditer(pattern,body,re.I):
     if m.start()<end:continue
     excerpts.append(body[max(m.start()-42,0,end):(end:=m.end()+100)])
     if len(excerpts)>15:break
    x={'url':str(r.url),'date':today(),'status':r.status_code,'title':norm(' '.join(t.xpath('//title/text()')))[:140],'headings':headings,'text':excerpts}
    j[u]=x;print(u,x['title'],len(body),flush=True)
  except Exception as e:print(u,e,flush=True)
  fn.write_text(json.dumps(j,ensure_ascii=False))
  time.sleep(2.1)
if __name__=='__main__':
 fn=Path('desk/sh-dining.json')
 if len(sys.argv)==1:records(pages,fn)
 else:
  j=json.loads(fn.read_text());pat=sys.argv[1];fp=sys.argv[2]if len(sys.argv)>2 else '.'
  for u,x in j.items():
   if not re.search(pat,u,re.I):continue
   print(x['url'],x.get('status'),str(x.get('headings',[]))[:120])
   print(' '.join(v for v in x.get('text',[]) if re.search(fp,v,re.I))[:820])
