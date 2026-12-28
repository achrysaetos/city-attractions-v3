from query import *
from public import *
from collections import Counter
pt=r'(?:20[012][0-9]|permanently closed|temporarily closed|closed|moved|relocated|opening|open now|castle|bakery|noodles?|noodle soup|dumplings?|moon ?cakes?|soup|halal|vegan|vegetarian|tea dance|tea|music|lamb|barbe?que|skewers?|chai|naan|dim sum|cocktails?|roasted|roasting|Bourbon|menu|hot ?pot|rice|beef|shrimp|chicken|duck|crab|pork|steak|cheese|pepper|villa|garden|historical|historic|private|atmosphere|book|bar|sichuan|Hui|Yunnan|toppings?|bar|dining|fresh|traditional|xinjiang|Jing.?an|Hongkou|Jiangsu|changshu|Xinhua|roof|house|dish|lunch|dinner|tiles?|Qingmeiju|Shanghai|sweets?|green|treasures?|terrace|abalone|venue|tasting|salad|custom|jacket|fitting|prescription|optical|sweater|cashmere|wool|shirt|coat|frame|glasses|agent|service|deliver|quality|scarf|knit|optical|coats|tailor|sizing|staff|measure|lemon|cocktails?|designer|direct|chocolate|flavour|flavor|truffle|signature|dance|sunday|deco|vintage|cosmetics|mirror|stairs|store|escalator|spiral|barrel|granite|views?|city|mall|curry|mutton|yak|dietary|pancake|spicy|sesame|mother|mushroom|potato|red bean|coffee|cake|tea house|martini|mocktail|Yunnanese|siu mai|stairs|bread|aubergine|juice|eggplant|cotton|jazz|rice wine|corn|rice cake|butter|cream|trout|fried|donuts?|spices?|glutinous|chili|花卷|汤包|老字号|总店|已关闭|关门|已搬迁|迁址|生煎|火锅|面条|烘焙|饭店|餐厅|上海|本帮菜|总店|烤鱼|月份|茶点|辣肉|丝绸|红烧肉|白斩鸡|土特产|烤鸭|海派|八宝鸭|花雕|开业)'
def signals(keys):
 fn=Path('desk/sh-signals.json')
 j=json.loads(fn.read_text())if fn.is_file()else {}
 index={o['key']:o for z in pool('sh') for o in z['obs']}
 ex=0
 for k in keys:
  if k not in index or k in j:continue
  x=index[k];u=x['url']
  if x['platform'] not in ('t','g'):continue
  try:
   r,t,d=get(u)
   if not t:
    print(k,r.status_code,flush=True)
    if r.status_code in (403,429):break
    ex+=1
    if ex>=3:break
   else:
    ex=0
    body=norm(' '.join(t.xpath('//body//text()[not(ancestor::script or ancestor::style)]')))
    anchors=re.split("Share Save|What do visitors|About Restaurant|Write a review|Your trip starts",body)
    if len(anchors)>1:body=' '.join(anchors[1:])
    words=Counter(x.lower() for x in re.findall(pt,body,re.I))
    yrs=Counter(s for s in re.findall(r'\b(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?) (?:\d{1,2},? )?(20\d\d)\b',body))
    tags=[q.strip() for q in t.xpath('//meta[@name="description"]/@content') if q.strip() and len(q)<280][:1]
    data=dict(url=str(r.url),date=today(),status=r.status_code,tags=tags,years=dict(yrs),terms=dict(words),title=norm(' '.join(t.xpath('//title/text()')))[:112])
    j[k]=data
    print(k,' '.join(x+'='+str(n)for x,n in words.most_common(9)),dict(yrs.most_common(3)),flush=True)
    fn.write_text(json.dumps(j,ensure_ascii=False))
  except Exception as e:print(k,e,flush=True)
  time.sleep(2)
if __name__=='__main__':signals(sys.argv[1:])
