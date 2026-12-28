from food import *
from intelligence import clean
def main(c,ks):
 dd={d['key']:d for d in load(c)}
 o=sorted(json.load(open('../common/geo/'+c+'-poi.json')),key=lambda a:a[1]);lat=[a[1] for a in o]
 from bisect import bisect_left as idx
 for k in ks:
  if k not in dd:continue
  d=dd[k];s=int(os.getenv('S',29));a,b=idx(lat,d['lat']-s/111000),idx(lat,d['lat']+s/111000)
  zz=[]
  for r in o[a:b]:
   if not r[3]:continue
   m=near({'lat':r[1],'lon':r[2]},d)
   if m<=s and len(set(r[3]))>=2 and not re.search('銀行|物流|洗衣|機構|停車|機車|公車|停放|電動|郵筒|公共廁所|牙科|學生|大樓|社區|辦事處|郵局|宮廟',r[3]):zz.append((m,r[3]+(' '+r[4][:18] if r[4] and r[3]!=r[4] else ''),r[0]))
  print(k,d['name'][:18],','.join(str(m)+' '+n+(' '+id if os.getenv('ID')else'')for m,n,id in sorted(zz)[:int(os.getenv('N',4))]))
if __name__=='__main__':
 c,*ks=sys.argv[1:];main(c,ks or sys.stdin.read().split())
