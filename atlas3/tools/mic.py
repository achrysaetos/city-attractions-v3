from public import *
base='https://guide.michelin.com/'
routes=dict(sh='en/cn/shanghai-municipality/shanghai',bj='en/cn/beijing-municipality/beijing',sz='en/cn/guangdong-province/shenzhen',ty='jp/en/tokyo-region/tokyo',ky='jp/en/kyoto-region/kyoto',os='jp/en/osaka-region/osaka')
def url(c):return base+routes[c]+'/restaurants'
def parse(t):
 title=clean(' '.join(t.xpath('//title/text()')))
 r=links(t,r'/(?:restaurant|restaurants)(?:/|$)')
 sub=[n for n in r if '/restaurant/' in n[1]]
 pg=[n for n in r if '/page/'in n[1]]
 h=t.xpath('//a[contains(@href,"/restaurant/") and contains(@class,"image-wrapper")]')
 more=[]
 if h:
  a=h[0]
  box=a.getparent().getparent()
  for x in [box,box.getparent(),box.getparent().getparent()]:more.append([list(x.attrib),x.get('class')])
  more.append([(x.tag,x.get('class'),x.get('title'),x.get('alt'),x.get('aria-label'),x.get('src','')[-45:])for x in box.xpath('.//img | .//i | .//span | .//div[@title]')][:15])
 return dict(title=title,restaurants=sub,pages=pg,att=more,headers=[clean(x.text_content())[:100]for x in t.xpath('//h1')],canon=t.xpath('//link[@rel="canonical"]/@href'),oth=links(t,'shanghai|beijing|guangdong|tokyo-region|kyoto-region|osaka-region|shenzhen')[:8])
def probe():
 f=Client(5.5)
 for c in sys.argv[1:]or routes:
  z=f.get(url(c),'raw/mic/'+c+'.test.json',parse)
  print(c,z.get('title'),z.get('headers'),z.get('canon'),str(z.get('att'))[:730],z.get('pages',[])[:1],z.get('oth',[])[:1],flush=True)
  if f.blocks:break
if __name__=='__main__':probe()
