from ta_place import *
def check(t):
 a=fact(t)
 text=clean(' '.join(t.xpath('//body//text()[not(ancestor::script) and not(ancestor::style)]')))
 chunks=[text[m.start()-12:m.end()+350]for m in re.finditer(r'Meeting|Pickup|Start point|end point|meeting| starting point|Itinerary|Pass by|Stops? at|minutes| itinerary',text[:18000])]
 a['itinerary']=chunks[:12]
 other=''.join(t.xpath('//script/text()')).replace('\\','')
 a['start']=list(dict.fromkeys(re.findall(r'"type":"START".{1,1100}?"centre":\{"latitude":[\d.]+,"longitude":[\d.]+\}',other)))[:1]
 return a
if __name__=='__main__':
 s=Client(7)
 for token in sys.argv[1:]:
  par,num=token.split('/')
  source=read('raw/tacheck/'+par+'.json')
  link=next(urljoin(source['source'],u)for label,u in source['related'] if '-d'+num+'-'in u)
  data=s.get(link,'raw/tacheck/'+par[:2]+'-p'+num+'.json',check)
  print(data.get('tables'),data.get('start'),'\n'+'\n'.join(data.get('itinerary',[]))[:1800])
