"""Inspect linked city travel guides for paired shopping and retail ratings."""
from public import *
from acquire import nextjs,ct_list
slugs=dict(sh='shanghai2',ty='tokyo294',os='osaka293',ky='kyoto430',bj='beijing1',sz='shenzhen26',tw='taipei360',hk='hongkong38',sg='singapore53')
def section(t):
 title=clean(' '.join(t.xpath('//title/text()')))[:129]
 body=clean(' '.join(t.xpath('//body//text()[not(ancestor::script or ancestor::style or ancestor::svg)]')))
 wl=links(t,'place|shopping|shops?|sight|market|shopp|night|baihuo|/gs/|tshop')
 try:v=nextjs(t)
 except:v={}
 p=v.get('initialState',{})
 print(title,body[:139],(str(v and list(v) or '')+' '+str(p and list(p)or''))[:220],flush=True)
 print([a for a in wl if re.search('购物|百货|士林|夜市|街区',a[0])][:5],flush=True)
 keys=[]
 for k,r in p.items():
  if type(r)==dict and len(r)>0:keys.append([k,list(r.keys())[:27]])
 return dict(title=title,length=len(body),paths=wl[:240],schema=keys[:28])
def run(c,pages):
 client=Client(6.9)
 for p in pages:
  u='https://you.ctrip.com/'+p+'/'+slugs[c]+'.html'
  v=client.get(u,'raw/cstores/'+c+'-'+p+'.json',section)
  if v:print(v.get('source'),v.get('length'),str(v.get('schema',[]))[:236],flush=True)
  if client.blocks:break
if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
