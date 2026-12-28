from county import *
def show(t):
 d=wander(t)
 def hierarchy(d,layer=0,key=''):
  if isinstance(d,dict):
   if 'latitude' in d or 'rating' in d:print(key,'props',list(d)[:27])
   if layer<4:
    for k,v in d.items():
     if len(str(v))>300 and k not in ['reviews','images','reviewSnippets','experienceMentions']:
      if layer<3:print(key,k,type(v).__name__,len(str(v)))
      hierarchy(v,layer+1,key+'/'+k)
  if isinstance(d,list) and d:hierarchy(d[0],layer+1,key+'[0]')
 hierarchy(d)
 return dict(title=t.xpath('//title/text()')[:1],canon=t.xpath('//link[@rel="canonical"]/@href')[:1],l=[s.text[:200] for s in t.xpath('//script[@type="application/ld+json"]')][:3])
if __name__=='__main__':
 f=Fetch(3)
 o=f.page('raw/detail-shape.json',WBASE+'/place/details/79599/sun-moon-lake',show)
 if o:print(o)

