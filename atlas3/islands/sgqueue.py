from sgpick import *
def queue(cats, sig='Review'):
 ps,rj=coverage('sg');dd=getdocs()
 for o in sorted(load('sg'),key=lambda d:(d['g'],d['area'],-d['v'])):
  if o['key'] in ps or o['key'] in rj or o['g'] not in cats or o['state']!=sig:continue
  k=o['key'];u=dd.get(k,'')
  m,b=fetch(u)if u else ({},'')
  result=str(m.get('code','-'))
  if result=='200' and re.search('not-found|404|page-not-found',m.get('final','')):result='404'
  if result=='200'and not guide(k):result='JS'
  pat=os.getenv('PAT','')
  if pat and not re.search(pat,k+' '+o['name']+' '+o['web']+' '+result,re.I): continue
  print(k,o['name'][:int(os.getenv('L',22))],result, (o['web'] if os.getenv('WEB') else o['addr'] if os.getenv('ADDR') else '')[:int(os.getenv('M',60))])
if __name__=='__main__': queue(*sys.argv[1:])
