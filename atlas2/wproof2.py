from v2 import *
from wl import *
def sample(t):
 d=wander(t)
 title=t.xpath('//title/text()')
 links=[(a.get('href'),clean(a.text_content())[:110]) for a in t.xpath('//a[@href]') if 'tripadvisor' in a.get('href').lower()]
 result={}
 def examine(q,loc,level):
  if level>7:return
  if type(q)==list and q:
   if isinstance(q[0],dict):examine(q[0],loc+'/0',level+1)
  elif type(q)==dict:
   if any('tripadvisor'in k.lower() for k in q):
    print('structure',loc,[k for k in q.keys() if 'tripadvisor'in k.lower()],flush=True)
    for k in q:
     if 'tripadvisor'in k.lower():
      v=q[k]
      if type(v)in(int,str,float)and len(str(v))<185:result[loc+'/'+k]=v
      if type(v)==dict:print('possible',k,list(v.keys())[:28])
   for k,v in q.items():
    if type(v)in(list,dict) and k not in ('reviews','images','reviewSnippets'):examine(v,loc+'/'+k,level+1)
 examine(d,'',0)
 return dict(title=title,links=links[:8],anchors=result)
def fetch(c,keys):
 d=get_sources(c);f=Fetch(12.5)
 for k in keys:
  url=d[k]['url']
  assert url.startswith('https://wanderlog.com/place/details/')
  x=f.page('checks/wproof/'+k+'.json',url,sample)
  if f.fail:break
  print(utc(),k,str(x)[:900],flush=True)
if __name__=='__main__':fetch(sys.argv[1],sys.argv[2:])
