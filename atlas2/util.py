import re,json,os,sys,time,math,urllib.parse,collections
from lxml import html
def tree(k):
 return html.fromstring(open('debug/'+k,'rb').read().decode())
def nextjs(t):
 return json.loads(t.xpath('//script[@id="__NEXT_DATA__"]')[0].text)['props']['pageProps']
def walk(d,path="",layers=2,t=1000):
 if layers==0: return
 if type(d)==dict:
  for k,v in d.items():
   if type(v) in (dict,list) and len(str(v))>t:print(path+k,type(v).__name__,len(v),len(str(v))); walk(v,path+k+'.',layers-1,t)
 if type(d)==list and d and type(d[0])==dict:walk(d[0],path+'0.',layers-1,t)
def links(t,rgx='',num=15,attr='href'):
 ll=[]
 for a in t.xpath('//a[@href]'):
  h=a.get(attr);name=" ".join(a.text_content().split())[:42]
  if re.search(rgx,h+' '+name,re.I) and h not in ll:print(h[:120],name);ll.append(h)
  if len(ll)>=num:return
def wander(t):
 return json.JSONDecoder().raw_decode(t.xpath('//script[contains(text(),"window.__MOBX_STATE__")]')[0].text.split('window.__MOBX_STATE__ = ')[1])[0]
