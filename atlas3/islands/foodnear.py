from guidesg import *
from difflib import SequenceMatcher as SM
def candidates():
 ds=[t for t in load('sg')if t['g']=='F' and t['lat']];ren={};met=set()
 for t in ds:
  ps=[]
  for u in t['alt']:
   clean=re.sub(r'(?:restaurant|seafood|bar|chinese|singapore|cafe|pizzeria|sushi|hawker|pizza|restaurant|drinks|Road|Street|dining|Kitchen|Coffee|Club|store|hotpot|Seafood|Chinese|Indian|Italian)',' ',u,flags=re.I)
   tokens={norm(x)for x in re.findall(r'[a-zA-Z0-9]{4,}',clean.lower())}
   core=norm(re.split(r' @|[（(]| \|| - ',clean)[0])
   if len(core)>=4 or tokens:ps.append((u[:27],core,tokens))
  ren[t['key']]=ps
 m=int(os.getenv('M',125));th=float(os.getenv('TH','.64'))
 for t in ds:
  for y in ds:
   i,j=t['key'],y['key']
   if i==j or (i,j) in met or abs(t['lat']-y['lat'])>m/111000 or abs(t['lon']-y['lon'])>m/110900 or near(t,y)>m:continue
   if not os.getenv('ALL') and 'Review'not in (t['state'],y['state']):continue
   met.add((j,i));ps=[]
   for a,b,c in ren[i][:3]:
    for d,e,f in ren[j][:3]:
     if len(b)<4 or len(e)<4:continue
     rat=max(SM(None,b,e).ratio(),float(bool((c&f)-set('orchard plaza millenia suntec korean city mall taka takashimaya funan bedok jumbo airport center changi bugis novena raffles rooftop centre hill road coffeeshop gardens orchardgateway marina shoppes café square east coast river south beach west aljunied colony hawker yakiniku merchant chicken rice taiwan beef soup express orchard central mount chinatown marina esplanade outlet fries united vivo harbour middle happy garden golden paradise original park world jewel cheese village fresh vietnamese sushi juice hotpot pizza coffee white soy grand tiong bahru food wing westgate paragon coffee seafood near upper'.split()))),int(min(len(b),len(e))>=5 and (b.startswith(e) or e.startswith(b))))
     if rat>=th and (SM(None,b,e).ratio()>=.73 or min(len(b),len(e))>=4 and (b[:5] in e or e[:5] in b) or str(a[:5]).lower()==str(d[:5]).lower()):ps.append((rat,a,d))
   if ps:
    r,a,d=max(ps)
    print(i,a,j,d,near(t,y),'m',round(r,2))
if __name__=='__main__':candidates()
